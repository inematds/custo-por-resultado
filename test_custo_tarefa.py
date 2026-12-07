"""Testes do custo_tarefa.py com um histórico FICTÍCIO (python3 -m unittest -v)."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import custo_tarefa as ct

PRECOS = {
    "moeda": "USD",
    "modelos": {"modelo-exato": {"entrada": 1, "saida": 2, "cache_escrita_5m": 0, "cache_escrita_1h": 0, "cache_leitura": 0}},
    "familias": {"opus": {"entrada": 10, "saida": 50, "cache_escrita_5m": 12.5, "cache_escrita_1h": 20, "cache_leitura": 1}},
    "padrao": {"entrada": 3, "saida": 15, "cache_escrita_5m": 0, "cache_escrita_1h": 0, "cache_leitura": 0.3},
}


def resposta(sid, mid, modelo, ts, **uso):
    return {"type": "assistant", "sessionId": sid, "requestId": "r" + mid, "timestamp": ts,
            "message": {"id": mid, "role": "assistant", "model": modelo, "usage": uso}}


class TestCusto(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        proj = base / "-home-exemplo-projetos-loja"
        (proj / "s1" / "subagents").mkdir(parents=True)
        linhas_s1 = [
            {"type": "user", "sessionId": "s1", "timestamp": "2026-11-10T12:00:00Z",
             "message": {"role": "user", "content": "Corrija o bug do carrinho"}},
            # a mesma resposta aparece em 2 linhas (2 blocos): deve contar uma vez
            resposta("s1", "m1", "claude-opus-x", "2026-11-10T12:01:00Z", input_tokens=1_000_000, output_tokens=100_000,
                     cache_creation_input_tokens=1_000_000, cache_read_input_tokens=1_000_000,
                     cache_creation={"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 1_000_000}),
            resposta("s1", "m1", "claude-opus-x", "2026-11-10T12:01:00Z", input_tokens=1_000_000, output_tokens=100_000,
                     cache_creation_input_tokens=1_000_000, cache_read_input_tokens=1_000_000,
                     cache_creation={"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 1_000_000}),
            resposta("s1", "m0", "<synthetic>", "2026-11-10T12:02:00Z", input_tokens=0, output_tokens=0),
        ]
        (proj / "s1.jsonl").write_text("\n".join(json.dumps(x) for x in linhas_s1) + "\nlinha quebrada\n")
        sub = [resposta("s1", "m2", "modelo-exato", "2026-11-10T12:30:00Z", input_tokens=1_000_000, output_tokens=1_000_000)]
        (proj / "s1" / "subagents" / "agent-a.jsonl").write_text(json.dumps(sub[0]) + "\n")
        s2 = [resposta("s2", "m3", "outro-modelo", "2026-11-12T09:00:00Z", input_tokens=1_000_000, output_tokens=0)]
        (proj / "s2.jsonl").write_text(json.dumps(s2[0]) + "\n")
        self.base, self.proj = base, proj

    def tearDown(self):
        self.tmp.cleanup()

    def sessoes(self, sub=True):
        return ct.ler_sessoes(ct.arquivos_do_projeto(self.proj, sub), self.proj.name)

    def test_conta_resposta_uma_vez_e_ignora_synthetic(self):
        s = self.sessoes()["s1"]
        self.assertEqual(s["modelos"]["claude-opus-x"]["chamadas"], 1)
        self.assertNotIn("<synthetic>", s["modelos"])

    def test_preco_por_familia_e_cache_1h(self):
        r = ct.resumir(self.sessoes()["s1"], PRECOS)
        opus = r["_detalhe"]["claude-opus-x"]
        # 1 mi entrada*10 + 0,1 mi saída*50 + 1 mi cache 1h*20 + 1 mi leitura*1 = 10+5+20+1
        self.assertAlmostEqual(opus["custo"], 36.0)
        self.assertEqual(opus["preco_origem"], "familia:opus")

    def test_subagente_entra_na_tarefa(self):
        r = ct.resumir(self.sessoes()["s1"], PRECOS)
        self.assertEqual(r["subagentes"], 1)
        self.assertAlmostEqual(r["custo"], 36.0 + 1 + 2)
        self.assertEqual(r["titulo"], "Corrija o bug do carrinho")
        sem = ct.resumir(self.sessoes(sub=False)["s1"], PRECOS)
        self.assertAlmostEqual(sem["custo"], 36.0)

    def test_modelo_desconhecido_usa_padrao(self):
        r = ct.resumir(self.sessoes()["s2"], PRECOS)
        self.assertEqual(r["sem_preco"], ["outro-modelo"])
        self.assertAlmostEqual(r["custo"], 3.0)

    def test_linha_de_comando_ultimas_e_csv(self):
        precos = Path(self.tmp.name) / "p.json"
        precos.write_text(json.dumps(PRECOS))
        out = io.StringIO()
        with redirect_stdout(out):
            rc = ct.main(["--base", str(self.base), "--projeto", "-home-exemplo-projetos-loja",
                          "--precos", str(precos), "--ultimas", "1", "--anonimo", "--csv", "-"])
        self.assertEqual(rc, 0)
        linhas = out.getvalue().strip().splitlines()
        self.assertEqual(len(linhas), 2)  # cabeçalho + 1 tarefa (s2, a mais recente)
        self.assertIn("outro-modelo", linhas[1])


if __name__ == "__main__":
    unittest.main()
