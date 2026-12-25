# Cost per result

[![Cost per result](guia/assets/banner-en.jpg)](https://inematds.github.io/custo-por-resultado/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

> **Note:** the script output, the `precos.json` keys, and the spreadsheet columns are in Portuguese.

A free kit for people who code with Claude Code and want to know how much each task the agent delivers costs,
not each token. A script reads the history Claude Code already saves on your computer and shows the estimated cost
of each session (one task). It also comes with a spreadsheet to turn that cost into a price per result and a guide
to which model to use at each step, so you only pay for the expensive model where it makes a difference. Requires Python 3 and
the Claude Code history; nothing leaves your machine.

📖 **Guide (landing page + how to use):** https://inematds.github.io/custo-por-resultado/guia/en/
🎬 **Video:** coming soon on the INEMA channel.

## How much it costs

The guide and the kit are free, and measuring costs doesn't use any AI. You need to already have Claude Code, with your plan or account. The prompts you paste into the AI use up your plan's limit; if your account is pay-as-you-go, you'll be charged. Check the price on the official site.

- **🧠 AI:** Explains how much each task cost, suggests where to use a cheaper model, and sets up the breakdown into steps. This uses up your plan's limit.
- **⚙️ Software, no AI:** The Python meter reads the history on your computer, adds up the tokens, and estimates the cost. The spreadsheet calculates price and margin. None of this uses AI.

## What’s in the kit

This kit helps you see what each task your agent delivers costs, spend less on expensive models, and set a price per result. Here’s what you get:

**The main pieces**

- **[Cost-per-task meter](custo_tarefa.py)**: reads your Claude Code history and shows the estimated cost of each conversation, the total cost, and the average cost per task.
- **[Editable price table](precos.json)**: stores the model prices used in the calculations and comes with example prices for you to check and replace.
- **[Model-per-step guide](MODELO-POR-ETAPA.en.md)**: shows when to use a cheap, mid-tier, or expensive model, with examples and reasons for each choice.
- **[Ready-made prompt for splitting up the steps](MODELO-POR-ETAPA.en.md)**: asks your AI to plan which model to use for each step in your project and waits for your approval before making any changes.
- **[Price-per-result spreadsheet](planilha-preco-por-resultado-br.csv)**: uses the numbers you enter to calculate the total cost, suggested price, and margin (what's left after costs).

**What else is included**

- **[Spreadsheet with decimal points](planilha-preco-por-resultado.csv)**: includes the same calculations and examples for spreadsheets set to English.
- **[Playbook for building the kit from scratch (in Portuguese)](PLAYBOOK.md)**: walks you through building the kit in nine steps, with commands, AI prompts, and fixes for common errors.
- **[Meter tests](test_custo_tarefa.py)**: use sample conversation history to verify the calculations and make sure the same response isn't counted twice.
- **[Model guide in English and Spanish](MODELO-POR-ETAPA.en.md)**: provides the model-per-step guide in two additional languages. This is the English version.

## Start with the request (no manual installation)

Open Claude Code (or Codex) in one of your project folders and paste:

```text
Read the repository https://github.com/inematds/custo-por-resultado (README, custo_tarefa.py,
MODELO-POR-ETAPA.md and the spreadsheet). Then, without changing anything in my project:
1. Download the kit into a separate folder and, from inside this project's folder, run custo_tarefa.py with
   --aqui --ultimas 10 --por-modelo (if it can't find it, use --listar-projetos and pick this project's folder).
2. Explain to me in plain language how much each task cost and which ones were the most expensive
   (the minutes in the table are open conversation time, not work time).
3. Tell me which steps of those tasks could go to a cheaper model, following MODELO-POR-ETAPA.md.
4. Help me fill in the price-per-result spreadsheet with one of my real tasks.
Remember that the prices in precos.json are examples: ask me to check them on the official site before concluding.
If you're going to show me the table outside of here, use --anonimo.
Don't install or change anything in my project before I say yes.
```

---

## The process, start to finish

| # | Step | Command | Who does it |
|---|---|---|---|
| 1 | Download the kit | `git clone https://github.com/inematds/custo-por-resultado && cd custo-por-resultado` | ⚙️ script |
| 2 | Check the prices | open `precos.json` and replace the example values with the ones from the provider's official page | 🧠 you, in the session |
| 3 | Find the project | `python3 custo_tarefa.py --listar-projetos` | ⚙️ script |
| 4 | Measure the tasks | from inside your project: `python3 <kit>/custo_tarefa.py --aqui --ultimas 10 --por-modelo` (or `--projeto <nome>`) | ⚙️ script |
| 5 | Save the measurement | `python3 custo_tarefa.py --projeto <nome> --desde 2026-11-01 --csv tarefas.csv` | ⚙️ script |
| 6 | Split the steps | paste the prompt from `MODELO-POR-ETAPA.en.md` into the project's Claude Code | 🧠 session |
| 7 | Measure again | repeat step 4 after moving steps to the cheaper model and compare | ⚙️ script |
| 8 | Price the result | open `planilha-preco-por-resultado-br.csv` (decimal comma) or the decimal-point version, delete the EXAMPLE rows, and add your own tasks | 🧠 you |
| 9 | Recurring report (optional) | `claude -p "Rode python3 custo_tarefa.py --todos --desde <data> --anonimo e resuma as 5 tarefas mais caras"` | 🤖 claude -p |

## Technical installation

**Prerequisites:** Python 3.9 or newer (standard library only, nothing to install) and Claude Code already used
on the machine (it saves the history in `~/.claude/projects/<projeto>/*.jsonl`). Tested on Linux; should run the same
on macOS. On Windows, the history lives in the user folder, under `.claude\projects`.

### Files

| File | What it is |
|---|---|
| `custo_tarefa.py` | reads the JSONL files, groups by session, sums tokens per model, and calculates the estimated cost |
| `precos.json` | **editable** price table (EXAMPLE values: check the official site) |
| `planilha-preco-por-resultado-br.csv` | spreadsheet template with 3 EXAMPLE rows and formulas, using `;` and decimal comma (Excel/Sheets set to Portuguese) |
| `planilha-preco-por-resultado.csv` | the same spreadsheet using `,` and decimal point (English-locale spreadsheets) |
| `MODELO-POR-ETAPA.en.md` | which type of model to use at each step + a prompt to build a router |
| `test_custo_tarefa.py` | tests using a fictional history |
| `PLAYBOOK.md` | how to build this kit from scratch (in Portuguese) |

### Script options

```text
--listar-projetos         lists the project folders and how many sessions each one has
--aqui                    the project for the current folder (run from inside your project)
--projeto <nome>          project folder (exact name or part of it; warns if it matches more than one)
--todos                   all projects
--ultimas N               only the N most recent tasks
--desde AAAA-MM-DD        only from that date onward
--por-modelo              breaks down input, output, cache written, and cache read per model
--csv arquivo.csv         writes one row per task and model (use - for the screen)
--anonimo                 hides the project name and the request text (good for showing to someone)
--sem-subagentes          doesn't add subagents to the task
--precos outro.json       uses a different price table
```

### Sample output (fictional)

```text
#  data              min  projeto        tarefa                                    modelo(s)              sub  tokens  custo USD
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
1  2026-11-03 09:12   34  loja-virtual   Corrija o cálculo do frete no carrinho    claude-sonnet-exemplo    0  2.1 mi       1.37
2  2026-11-03 14:40   95  loja-virtual   Crie a tela de cupons com testes          claude-opus-exemplo      2  9.8 mi       8.02
3  2026-11-04 10:05   12  loja-virtual   Classifique os 300 pedidos de suporte     claude-haiku-exemplo     0  1.2 mi       0.19
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
TOTAL: 3 tarefa(s), 13.1 mi tokens, USD 9.58  (média USD 3.19 por tarefa)
```

### How it works under the hood

- **`min` column:** time between the first and last message of the conversation (open conversation), not work time.
  Don't copy this number into the spreadsheet's `minutos_humanos`.
- **One session = one task.** The `*/subagents/*.jsonl` files from the same session are included in the total (`sub` column).
- **No double counting.** A single model response becomes several lines in the JSONL with the same `usage`; the script counts
  each (`message.id`, `requestId`) pair only once. `<synthetic>` lines and broken lines are ignored.
- **Four token types:** input (`input_tokens`), output (`output_tokens`), cache written
  (`cache_creation_input_tokens`, split into 5 min and 1 h when the JSONL includes the detail), and cache read
  (`cache_read_input_tokens`). Each one has its own price in `precos.json`.
- **Price per model:** exact name in `modelos`; otherwise the first family contained in the name (`opus`, `sonnet`,
  `haiku`…); otherwise `padrao`, with a warning at the end of the table.
- **Subscription:** if you're on a monthly plan, the number is what the task would cost if you paid per token,
  not your bill. It's useful for comparing tasks and for pricing what you deliver.

### Spreadsheet

Spreadsheet apps set to Portuguese (decimal comma): open `planilha-preco-por-resultado-br.csv`. Spreadsheet apps set to English: the version
without `-br`. Use a single currency: convert the script's cost before pasting it.
`custo_total = custo_ia + minutos/60 × valor_hora` · `preco_sugerido = valor_entregue × fatia_do_valor` ·
`margem = (preço − custo_total) / preço`. The 3 rows are a **fictional example**: delete them and add your own.

### Tests

```bash
python3 -m unittest -v test_custo_tarefa
```

They cover: a response repeated across several lines counted once, `<synthetic>` lines and broken lines ignored,
price by family and 1 h cache, subagent added to the task (and excluded with `--sem-subagentes`), a model without
a price falling back to `padrao`, and the command line with `--ultimas`, `--anonimo`, and `--csv -`.

## Three views

- **Roadmap (understand):** the [guide](https://inematds.github.io/custo-por-resultado/guia/en/).
- **Playbook (build from scratch):** [PLAYBOOK.md](PLAYBOOK.md) (in Portuguese).
- **Kit (use now):** this repository.

## License

MIT. Free content from [INEMA.CLUB](https://inema.club).
