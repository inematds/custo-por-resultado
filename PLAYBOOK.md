# PLAYBOOK — Custo por resultado, da pasta vazia ao kit funcionando

[Guia](https://inematds.github.io/custo-por-resultado/guia/) · [README](README.md) · **Playbook** · [Repositório](https://github.com/inematds/custo-por-resultado)

## 1. O que você vai construir

Um medidor que diz **quanto custou cada tarefa** que o seu agente entregou no Claude Code, mais as duas peças que
transformam esse número em decisão: qual modelo usar em cada etapa e qual preço cobrar pelo resultado.

Resultado final: você roda `python3 custo_tarefa.py --projeto <nome> --ultimas 10` e vê uma tabela com data,
duração, pedido, modelos, tokens e custo estimado de cada sessão, com total e média por tarefa.

```text
~/.claude/projects/<projeto>/*.jsonl  ──►  custo_tarefa.py  ──►  tabela / CSV por tarefa
   (histórico que o Claude Code grava)         ▲                        │
                                         precos.json              planilha-preco-por-resultado.csv
                                       (você confere)             (custo → preço → margem)
                                                                        │
                                       MODELO-POR-ETAPA.md ◄────────────┘
                                 (move etapas para o modelo barato e mede de novo)
```

## 2. Antes de começar

- **Python 3.9+** (só biblioteca padrão; nada de `pip install`).
- **Claude Code** já usado na máquina: é ele que grava `~/.claude/projects/<projeto>/<sessão>.jsonl`.
- **Git** (para baixar ou versionar).
- **Custo:** zero. O script só lê arquivos locais; não chama nenhuma API. (07/12/2026)
- **Testado em:** Linux (Ubuntu), Python 3.12, histórico do Claude Code de dezembro de 2026.

Termos: **token** é o pedaço de texto que o modelo cobra; **cache** é o trecho do contexto que o modelo guarda
para não reler do zero (escrever no cache custa mais, ler do cache custa bem menos); **sessão** é uma conversa
do Claude Code, do primeiro pedido ao fim. Aqui, **uma sessão = uma tarefa**.

## 3. A árvore final

```text
custo-por-resultado/
├── custo_tarefa.py                    # o medidor (lê JSONL, agrupa por sessão, calcula custo)
├── precos.json                        # tabela de preços editável (valores de EXEMPLO)
├── test_custo_tarefa.py               # testes com histórico fictício
├── planilha-preco-por-resultado-br.csv  # custo → preço sugerido → margem (3 linhas de EXEMPLO; ; e vírgula decimal)
├── planilha-preco-por-resultado.csv   # a mesma, com , e ponto decimal
├── MODELO-POR-ETAPA.md                # qual modelo em cada etapa + prompt do roteador
├── README.md / README.en.md / README.es.md
├── PLAYBOOK.md                        # este arquivo
├── LICENSE                            # MIT
└── guia/                              # página do GitHub Pages (PT, en/, es/)
```

## 4. Passos

### Passo 1 — Criar a pasta e o git

- **Objetivo:** ter um lugar versionado para o kit.
- **Quem faz:** 🧠 você
- **Comando:**

```bash
mkdir -p ~/projetos/custo-por-resultado && cd ~/projetos/custo-por-resultado
git init -b main
```

- **Conferência:** `git status` → `On branch main` / `No commits yet`.

### Passo 2 — Olhar o formato do histórico

- **Objetivo:** ver com os próprios olhos o que o Claude Code grava antes de escrever o leitor.
- **Quem faz:** ⚙️ script
- **Comando:**

```bash
ls ~/.claude/projects/ | head
F=$(ls -t ~/.claude/projects/*/*.jsonl | head -1)
python3 -c "
import json,sys
for l in open('$F'):
    d=json.loads(l); m=d.get('message')
    if isinstance(m,dict) and m.get('usage'):
        print(d['sessionId'], d.get('requestId'), m.get('id'), m.get('model')); print(m['usage']); break"
```

- **Conferência:** aparece um `usage` com `input_tokens`, `output_tokens`, `cache_creation_input_tokens`,
  `cache_read_input_tokens` (e, nas versões novas, `cache_creation` com `ephemeral_5m_input_tokens` e
  `ephemeral_1h_input_tokens`).
- **O que aprender aqui:** a mesma resposta (`message.id`) aparece em várias linhas, uma por bloco, sempre com o
  mesmo `usage`. Somar todas as linhas conta em dobro. E os subagentes ficam em `<sessão>/subagents/*.jsonl`.

### Passo 3 — A tabela de preços

- **Objetivo:** separar os números (que mudam) do código.
- **Quem faz:** 🧠 você
- **Arquivo:** `precos.json`, com `modelos` (nome exato), `familias` (`opus`, `sonnet`, `haiku`… casam por
  trecho do nome) e `padrao`. Cada entrada tem `entrada`, `saida`, `cache_escrita_5m`, `cache_escrita_1h` e
  `cache_leitura`, em dólares por milhão de tokens. O arquivo do repo traz **valores de exemplo**, marcados no
  campo `_aviso`.
- **Conferência:** `python3 -m json.tool precos.json > /dev/null && echo ok` → `ok`.
- **Antes de usar para cobrar alguém:** troque os valores pelos da página oficial de preços do fornecedor.

### Passo 4 — O medidor

- **Objetivo:** ler o histórico, agrupar por sessão e calcular o custo.
- **Quem faz:** 🤖 Claude Code (ou copie `custo_tarefa.py` do repo; ~300 linhas)
- **Prompt:**

```text
Crie custo_tarefa.py (python3, só biblioteca padrão) que:
- lê ~/.claude/projects/<projeto>/*.jsonl e também <sessão>/subagents/*.jsonl;
- agrupa por sessionId (uma sessão = uma tarefa; subagentes somam na tarefa da sessão);
- conta cada resposta uma vez só, pela chave (message.id, requestId); ignora model "<synthetic>" e linhas inválidas;
- soma por modelo: input_tokens, output_tokens, cache_creation_input_tokens (separando 5m/1h pelo campo
  cache_creation quando existir), cache_read_input_tokens;
- calcula custo com precos.json (nome exato > família contida no nome > padrao, avisando quando cair no padrao);
- guarda a data de início, a duração em minutos e o primeiro pedido do usuário (sem marcas de sistema) como título;
- opções: --listar-projetos, --aqui (projeto da pasta atual), --projeto (aceitando nome que começa com "-"; avisa se casar com mais de um), --todos, --ultimas N,
  --desde AAAA-MM-DD, --csv ARQUIVO|-, --por-modelo, --anonimo, --sem-subagentes, --precos;
- imprime tabela com total e média por tarefa e avisa que é custo ESTIMADO com preços de exemplo.
```

- **Trecho que importa** (a deduplicação):

```python
chave = (msg.get("id"), d.get("requestId"))
if chave != (None, None):
    if chave in vistos:
        continue
    vistos.add(chave)
```

- **Conferência:** `python3 custo_tarefa.py --listar-projetos` → uma linha por projeto, com o número de sessões.

### Passo 5 — Testes com histórico fictício

- **Objetivo:** provar as regras sem depender dos seus dados.
- **Quem faz:** 🤖 Claude Code (ou copie `test_custo_tarefa.py`)
- **Prompt:**

```text
Crie test_custo_tarefa.py (unittest) que monta numa pasta temporária um projeto fictício com:
uma sessão em que a mesma resposta aparece em 2 linhas, uma linha <synthetic>, uma linha quebrada,
um subagente com modelo de nome exato e uma segunda sessão com modelo sem preço.
Teste: contagem única, preço por família com cache 1h, subagente somado (e fora com --sem-subagentes),
modelo sem preço caindo em padrao, e a linha de comando com --ultimas 1 --anonimo --csv -.
```

- **Comando:** `python3 -m unittest -v test_custo_tarefa`
- **Conferência:** → `Ran 5 tests` … `OK`.

### Passo 6 — Medir de verdade

- **Objetivo:** ver o custo das suas últimas tarefas.
- **Quem faz:** ⚙️ script
- **Comando:**

```bash
python3 custo_tarefa.py --listar-projetos
python3 custo_tarefa.py --projeto <parte-do-nome> --ultimas 5 --por-modelo
# ou, de dentro da pasta do seu projeto:
python3 ~/projetos/custo-por-resultado/custo_tarefa.py --aqui --ultimas 5
python3 custo_tarefa.py --projeto <parte-do-nome> --desde 2026-11-01 --csv tarefas.csv
```

- **Conferência:** a tabela termina em `TOTAL: 5 tarefa(s), … tokens, USD …  (média USD … por tarefa)` e o
  `tarefas.csv` tem uma linha por tarefa e modelo. Saída de exemplo (fictícia) no README.

### Passo 7 — Planilha de preço por resultado

- **Objetivo:** sair de "quanto gastei" para "quanto cobro".
- **Quem faz:** 🧠 você
- **Arquivo:** `planilha-preco-por-resultado.csv` (completo):

```csv
tarefa,custo_ia_por_tarefa,minutos_humanos,valor_hora_humana,custo_total,valor_entregue_ao_cliente,fatia_do_valor,preco_sugerido,margem,observacao
EXEMPLO - triagem de 200 e-mails de suporte por dia,0.80,10,60,=B2+C2/60*D2,400,0.25,=F2*G2,=(H2-E2)/H2,EXEMPLO FICTÍCIO: troque pelos seus números
EXEMPLO - relatório semanal de vendas com gráficos,2.50,30,60,=B3+C3/60*D3,600,0.20,=F3*G3,=(H3-E3)/H3,EXEMPLO FICTÍCIO: troque pelos seus números
EXEMPLO - correção de bug com teste e pull request,6.00,45,80,=B4+C4/60*D4,500,0.30,=F4*G4,=(H4-E4)/H4,EXEMPLO FICTÍCIO: troque pelos seus números
```

- **Versão para planilha em português:** `planilha-preco-por-resultado-br.csv`, igual, com `;` separando colunas e vírgula decimal.
- **Conferência:** aberta no Google Planilhas, a linha 2 mostra `custo_total` 10,80, `preco_sugerido` 100 e
  `margem` 0,892 (89%).

### Passo 8 — Modelo por etapa

- **Objetivo:** pagar o modelo caro só onde ele muda o resultado.
- **Quem faz:** 🧠 sessão no Claude Code do seu projeto
- **Arquivo:** `MODELO-POR-ETAPA.md` (tabela etapa × tipo de modelo e o prompt do roteador).
- **Comando:** cole o prompt do fim do `MODELO-POR-ETAPA.md` no Claude Code do seu projeto e responda "sim"
  só ao que fizer sentido.
- **Conferência:** repita o Passo 6 depois da mudança; a coluna `modelo(s)` passa a mostrar mais de um modelo
  nas tarefas e o custo médio por tarefa deve cair sem aumentar o retrabalho.

### Passo 9 — Publicar (opcional)

- **Objetivo:** pôr o kit e o guia no ar.
- **Quem faz:** 🧠 você
- **Comando:**

```bash
git add -A && git commit -m "kit custo-por-resultado"
gh repo create <sua-conta>/custo-por-resultado --public --source=. --push
gh api -X POST repos/<sua-conta>/custo-por-resultado/pages -f build_type=workflow
```

- **Conferência:** `curl -o /dev/null -s -w "%{http_code}" https://<sua-conta>.github.io/custo-por-resultado/guia/` → `200`
  (o primeiro deploy leva alguns minutos).

## 5. Agendamento e monitoramento (opcional)

Um relatório semanal das tarefas mais caras, pela sua assinatura do Claude Code:

```cron
# toda segunda às 8h
0 8 * * 1 cd ~/projetos/custo-por-resultado && python3 custo_tarefa.py --todos --desde $(date -d '7 days ago' +\%F) --anonimo > ~/custo-semana.txt 2>&1
```

- **Logs:** `~/custo-semana.txt`. **Rodou?** `ls -l ~/custo-semana.txt` mostra a data de segunda.
- **Parar:** `crontab -e` e apagar a linha.

## 6. Quando der errado

| Sintoma | Causa | Correção |
|---|---|---|
| `error: argument --projeto: expected one argument` | a pasta começa com `-` e o argparse acha que é outra opção | o script já trata; em versões antigas use `--projeto=-home-...` ou só parte do nome |
| Custo parece o dobro do esperado | somou todas as linhas da mesma resposta | deduplicar por (`message.id`, `requestId`), Passo 4 |
| `Aviso: sem preço próprio … usei 'padrao'` | modelo novo sem entrada no `precos.json` | acrescente o nome em `modelos` ou a família em `familias` |
| `Nenhuma tarefa com uso de modelo encontrada` | filtro `--desde` muito recente ou projeto errado | rode `--listar-projetos` e tire o filtro |
| Planilha mostra as fórmulas como texto ou tudo numa coluna | a planilha usa vírgula como decimal | abra a versão `-br.csv` |

## 7. Próximos passos

- **Por cliente:** use uma pasta de projeto por cliente e rode `--projeto <cliente>` no fim do mês.
- **Por etapa:** com subagentes por etapa (Passo 8), o `--por-modelo` mostra quanto cada tipo de modelo pesou.
- **Outra ferramenta:** o mesmo raciocínio vale para qualquer agente que grave `usage` por chamada; troque só a função
  `ler_sessoes`.
