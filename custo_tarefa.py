#!/usr/bin/env python3
"""custo_tarefa.py — quanto custou cada tarefa que o seu agente entregou.

Lê o histórico que o Claude Code grava em ~/.claude/projects/<projeto>/*.jsonl,
trata cada sessão como UMA tarefa (subagentes dela entram na conta), soma os
tokens por modelo e calcula um custo ESTIMADO com a tabela de precos.json.

Só biblioteca padrão. Nada sai da sua máquina.

Exemplos:
  python3 custo_tarefa.py --listar-projetos
  python3 custo_tarefa.py --projeto meu-app --ultimas 5
  python3 custo_tarefa.py --projeto meu-app --desde 2026-11-01 --csv tarefas.csv
  python3 custo_tarefa.py --todos --ultimas 20 --anonimo
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BASE_PADRAO = Path.home() / ".claude" / "projects"
CAMPOS = ("entrada", "saida", "cache_escrita_5m", "cache_escrita_1h", "cache_leitura")


# ---------------------------------------------------------------- preços
def carregar_precos(caminho: Path) -> dict:
    with open(caminho, encoding="utf-8") as f:
        p = json.load(f)
    for chave in ("modelos", "familias", "padrao"):
        p.setdefault(chave, {})
    return p


def preco_do_modelo(precos: dict, modelo: str) -> tuple[dict, str]:
    """Devolve (tabela, de_onde_veio). de_onde_veio: 'exato', 'familia:<x>' ou 'padrao'."""
    if modelo in precos["modelos"]:
        return precos["modelos"][modelo], "exato"
    nome = modelo.lower()
    for familia, tabela in precos["familias"].items():
        if familia.lower() in nome:
            return tabela, f"familia:{familia}"
    return precos["padrao"], "padrao"


def custo(tokens: dict, tabela: dict) -> float:
    return sum(tokens.get(c, 0) * float(tabela.get(c, 0)) for c in CAMPOS) / 1_000_000


# ---------------------------------------------------------------- leitura
def arquivos_do_projeto(pasta: Path, com_subagentes: bool) -> list[Path]:
    arqs = sorted(pasta.glob("*.jsonl"))
    if com_subagentes:
        arqs += sorted(pasta.glob("*/subagents/*.jsonl"))
    return arqs


def texto_do_pedido(msg) -> str:
    """Primeiro texto do usuário que pareça um pedido (ignora marcas de sistema)."""
    if not isinstance(msg, dict) or msg.get("role") != "user":
        return ""
    conteudo = msg.get("content")
    if isinstance(conteudo, str):
        textos = [conteudo]
    elif isinstance(conteudo, list):
        textos = [b.get("text", "") for b in conteudo if isinstance(b, dict) and b.get("type") == "text"]
    else:
        return ""
    for t in textos:
        t = " ".join(t.split())
        if t and not t.startswith("<") and not t.startswith("Caveat:"):
            return t
    return ""


def ler_sessoes(arquivos: list[Path], projeto: str) -> dict:
    """Agrupa por sessão. Devolve {sessao: {...}}."""
    sessoes: dict[str, dict] = {}
    vistos: set = set()
    for arq in arquivos:
        eh_sub = arq.parent.name == "subagents"
        sessao_arquivo = arq.parent.parent.name if eh_sub else arq.stem
        try:
            fh = open(arq, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for linha in fh:
                linha = linha.strip()
                if not linha:
                    continue
                try:
                    d = json.loads(linha)
                except json.JSONDecodeError:
                    continue
                if not isinstance(d, dict):
                    continue
                sid = d.get("sessionId") or sessao_arquivo
                s = sessoes.setdefault(sid, {
                    "sessao": sid, "projeto": projeto, "inicio": None, "fim": None,
                    "titulo": "", "modelos": {}, "subagentes": set(),
                })
                ts = d.get("timestamp")
                if isinstance(ts, str):
                    if s["inicio"] is None or ts < s["inicio"]:
                        s["inicio"] = ts
                    if s["fim"] is None or ts > s["fim"]:
                        s["fim"] = ts
                msg = d.get("message")
                if not s["titulo"] and not eh_sub and d.get("type") == "user":
                    s["titulo"] = texto_do_pedido(msg)
                if not isinstance(msg, dict):
                    continue
                uso = msg.get("usage")
                modelo = msg.get("model") or "desconhecido"
                if not isinstance(uso, dict) or modelo == "<synthetic>":
                    continue
                # Uma resposta do modelo pode virar várias linhas no JSONL (uma por bloco),
                # todas com o mesmo usage. Conta uma vez só.
                chave = (msg.get("id"), d.get("requestId"))
                if chave != (None, None):
                    if chave in vistos:
                        continue
                    vistos.add(chave)
                if eh_sub:
                    s["subagentes"].add(arq.stem)
                cc = uso.get("cache_creation") if isinstance(uso.get("cache_creation"), dict) else None
                escrita_total = int(uso.get("cache_creation_input_tokens") or 0)
                if cc:
                    e1h = int(cc.get("ephemeral_1h_input_tokens") or 0)
                    e5m = int(cc.get("ephemeral_5m_input_tokens") or 0)
                    resto = escrita_total - e1h - e5m
                    e5m += max(resto, 0)
                else:
                    e1h, e5m = 0, escrita_total
                t = s["modelos"].setdefault(modelo, dict.fromkeys(CAMPOS, 0) | {"chamadas": 0})
                t["entrada"] += int(uso.get("input_tokens") or 0)
                t["saida"] += int(uso.get("output_tokens") or 0)
                t["cache_escrita_5m"] += e5m
                t["cache_escrita_1h"] += e1h
                t["cache_leitura"] += int(uso.get("cache_read_input_tokens") or 0)
                t["chamadas"] += 1
    # tira sessões sem nenhuma chamada ao modelo
    return {k: v for k, v in sessoes.items() if v["modelos"]}


# ---------------------------------------------------------------- saída
def data_local(iso: str | None) -> str:
    if not iso:
        return "?"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso[:16]


def minutos(ini: str | None, fim: str | None) -> int:
    try:
        a = datetime.fromisoformat(ini.replace("Z", "+00:00"))
        b = datetime.fromisoformat(fim.replace("Z", "+00:00"))
        return max(int((b - a).total_seconds() // 60), 0)
    except (AttributeError, ValueError):
        return 0


def resumir(s: dict, precos: dict) -> dict:
    total_tokens = 0
    total_custo = 0.0
    sem_preco = []
    for modelo, t in s["modelos"].items():
        tabela, origem = preco_do_modelo(precos, modelo)
        t["custo"] = custo(t, tabela)
        t["preco_origem"] = origem
        if origem == "padrao":
            sem_preco.append(modelo)
        total_custo += t["custo"]
        total_tokens += sum(t[c] for c in CAMPOS)
    return {
        "data": data_local(s["inicio"]),
        "minutos": minutos(s["inicio"], s["fim"]),
        "projeto": s["projeto"],
        "sessao": s["sessao"],
        "titulo": s["titulo"],
        "modelos": ", ".join(sorted(s["modelos"], key=lambda m: -s["modelos"][m]["custo"])),
        "subagentes": len(s["subagentes"]),
        "tokens": total_tokens,
        "custo": total_custo,
        "sem_preco": sem_preco,
        "_detalhe": s["modelos"],
    }


def fmt_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mi"
    if n >= 1_000:
        return f"{n / 1_000:.0f} mil"
    return str(n)


def cortar(txt: str, n: int) -> str:
    return txt if len(txt) <= n else txt[: n - 1] + "…"


def imprimir_tabela(linhas: list[dict], moeda: str, por_modelo: bool, anonimo: bool, larg_titulo: int) -> None:
    cab = ["#", "data", "min", "projeto", "tarefa", "modelo(s)", "sub", "tokens", f"custo {moeda}"]
    corpo = []
    for i, l in enumerate(linhas, 1):
        corpo.append([
            str(i), l["data"], str(l["minutos"]),
            "—" if anonimo else cortar(l["projeto"], 28),
            "—" if anonimo else cortar(l["titulo"] or "(sem texto)", larg_titulo),
            cortar(l["modelos"], 34), str(l["subagentes"]),
            fmt_tokens(l["tokens"]), f"{l['custo']:.2f}",
        ])
    larg = [max(len(c[i]) for c in [cab] + corpo) for i in range(len(cab))]
    direita = {0, 2, 6, 7, 8}

    def linha(cols):
        return "  ".join(c.rjust(larg[i]) if i in direita else c.ljust(larg[i]) for i, c in enumerate(cols))

    print(linha(cab))
    print("  ".join("-" * w for w in larg))
    for i, c in enumerate(corpo):
        print(linha(c))
        if por_modelo:
            for modelo, t in sorted(linhas[i]["_detalhe"].items(), key=lambda kv: -kv[1]["custo"]):
                print(f"{'':>{larg[0]}}    └ {modelo}: entrada {fmt_tokens(t['entrada'])}, saída {fmt_tokens(t['saida'])}, "
                      f"cache escrito {fmt_tokens(t['cache_escrita_5m'] + t['cache_escrita_1h'])}, "
                      f"cache lido {fmt_tokens(t['cache_leitura'])} → {t['custo']:.2f} ({t['preco_origem']})")
    total = sum(l["custo"] for l in linhas)
    tokens = sum(l["tokens"] for l in linhas)
    print("  ".join("-" * w for w in larg))
    print(f"TOTAL: {len(linhas)} tarefa(s), {fmt_tokens(tokens)} tokens, {moeda} {total:.2f}"
          f"  (média {moeda} {total / max(len(linhas), 1):.2f} por tarefa)")


def gravar_csv(linhas: list[dict], destino: str, anonimo: bool) -> None:
    campos = ["data", "minutos", "projeto", "sessao", "tarefa", "modelo", "chamadas",
              "entrada", "saida", "cache_escrita_5m", "cache_escrita_1h", "cache_leitura", "custo_estimado"]
    fh = sys.stdout if destino == "-" else open(destino, "w", newline="", encoding="utf-8")
    try:
        w = csv.writer(fh)
        w.writerow(campos)
        for l in linhas:
            for modelo, t in l["_detalhe"].items():
                w.writerow([
                    l["data"], l["minutos"],
                    "" if anonimo else l["projeto"], l["sessao"],
                    "" if anonimo else l["titulo"], modelo, t["chamadas"],
                    t["entrada"], t["saida"], t["cache_escrita_5m"], t["cache_escrita_1h"],
                    t["cache_leitura"], f"{t['custo']:.4f}",
                ])
    finally:
        if fh is not sys.stdout:
            fh.close()


# ---------------------------------------------------------------- main
def escolher_projetos(base: Path, nome: str | None, todos: bool) -> list[Path]:
    pastas = sorted(p for p in base.iterdir() if p.is_dir())
    if todos:
        return pastas
    exato = [p for p in pastas if p.name == nome]
    if exato:
        return exato
    return [p for p in pastas if nome.lower() in p.name.lower()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Custo estimado de cada tarefa (sessão) do Claude Code, a partir do histórico local.")
    ap.add_argument("--base", default=str(BASE_PADRAO), help="pasta dos históricos (padrão: ~/.claude/projects)")
    ap.add_argument("--projeto", help="nome da pasta do projeto em --base (ou parte do nome)")
    ap.add_argument("--aqui", action="store_true", help="o projeto da pasta atual (rode de dentro do seu projeto)")
    ap.add_argument("--todos", action="store_true", help="todos os projetos")
    ap.add_argument("--listar-projetos", action="store_true", help="lista as pastas de projeto e sai")
    ap.add_argument("--ultimas", type=int, help="só as N tarefas mais recentes")
    ap.add_argument("--desde", help="só tarefas a partir desta data (AAAA-MM-DD)")
    ap.add_argument("--precos", default=str(AQUI / "precos.json"), help="tabela de preços (padrão: precos.json ao lado)")
    ap.add_argument("--csv", metavar="ARQUIVO", help="grava CSV (uma linha por tarefa e modelo); use - para a tela")
    ap.add_argument("--por-modelo", action="store_true", help="mostra o detalhe de tokens por modelo em cada tarefa")
    ap.add_argument("--sem-subagentes", action="store_true", help="não soma os subagentes na tarefa")
    ap.add_argument("--anonimo", action="store_true", help="esconde nome do projeto e texto do pedido")
    ap.add_argument("--largura-tarefa", type=int, default=40, help="caracteres do pedido na tabela (padrão 40)")
    # As pastas do Claude Code começam com "-" (ex.: -home-voce-projetos-app); o argparse
    # acharia que é outra opção. Junta "--projeto -x" em "--projeto=-x".
    argv = list(sys.argv[1:] if argv is None else argv)
    for i in range(len(argv) - 1):
        if argv[i] == "--projeto" and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"--projeto={argv[i + 1]}", ""]
    a = ap.parse_args([x for x in argv if x != ""])

    base = Path(os.path.expanduser(a.base))
    if not base.is_dir():
        print(f"Não achei a pasta de históricos: {base}", file=sys.stderr)
        return 2

    if a.listar_projetos:
        for p in sorted(base.iterdir()):
            if p.is_dir():
                n = len(list(p.glob("*.jsonl")))
                if n:
                    print(f"{n:5d} sessões  {p.name}")
        return 0

    if a.aqui:
        # O Claude Code guarda cada projeto numa pasta com o caminho trocado por "-"
        # (ex.: /home/voce/app -> -home-voce-app).
        a.projeto = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
        if not (base / a.projeto).is_dir():
            print(f"Não achei o histórico desta pasta ({a.projeto}) em {base}. "
                  "Rode --listar-projetos e use --projeto <nome>.", file=sys.stderr)
            return 1
    if not a.projeto and not a.todos:
        ap.error("diga --aqui, --projeto <nome> ou --todos (veja os nomes com --listar-projetos)")

    precos = carregar_precos(Path(a.precos))
    pastas = escolher_projetos(base, a.projeto, a.todos)
    if not pastas:
        print(f"Nenhum projeto com '{a.projeto}' em {base}. Rode --listar-projetos.", file=sys.stderr)
        return 1
    if len(pastas) > 1 and not a.todos:
        print(f"Aviso: '{a.projeto}' casou com {len(pastas)} projetos e todos entram na soma: "
              + ", ".join(p.name for p in pastas[:5]) + (" …" if len(pastas) > 5 else ""), file=sys.stderr)

    sessoes: dict = {}
    for p in pastas:
        sessoes.update(ler_sessoes(arquivos_do_projeto(p, not a.sem_subagentes), p.name))

    linhas = [resumir(s, precos) for s in sessoes.values()]
    if a.desde:
        linhas = [l for l in linhas if l["data"] >= a.desde]
    linhas.sort(key=lambda l: l["data"])
    if a.ultimas:
        linhas = linhas[-a.ultimas:]
    if not linhas:
        print("Nenhuma tarefa com uso de modelo encontrada nesse filtro.", file=sys.stderr)
        return 1

    if a.csv:
        gravar_csv(linhas, a.csv, a.anonimo)
        if a.csv == "-":
            return 0
        print(f"CSV gravado em {a.csv}", file=sys.stderr)

    imprimir_tabela(linhas, precos.get("moeda", "USD"), a.por_modelo, a.anonimo, a.largura_tarefa)
    sem_preco = sorted({m for l in linhas for m in l["sem_preco"]})
    if sem_preco:
        print(f"\nAviso: sem preço próprio em precos.json, usei 'padrao' para: {', '.join(sem_preco)}")
    print("\n'min' = tempo entre a primeira e a última mensagem da conversa (conversa aberta), não tempo de trabalho.")
    print("Custo ESTIMADO com os preços de precos.json (valores de exemplo: confira no site oficial).")
    print("Se você usa assinatura (Pro/Max), isto é o quanto a tarefa custaria pagando por token, não a sua fatura.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
