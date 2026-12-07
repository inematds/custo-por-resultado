# Model per step: use the expensive one only where it's needed

[Português](MODELO-POR-ETAPA.md) · **🇺🇸 English** · [Español](MODELO-POR-ETAPA.es.md)

An agent task is almost never a single thing. "Answer the support requests" means reading, sorting,
pulling data, deciding, writing and checking. Each step needs a different level of reasoning.
Paying for the most expensive model on every step is like calling in the chief engineer to stamp envelopes.

This guide doesn't list prices because they change. Always check the provider's official page
and put the numbers in this kit's `precos.json`.

## The three types of model

| Type | In Claude terms | Use it when the step… |
|---|---|---|
| **Cheap and fast** | Haiku family | has a right answer and a fixed format, and you can check it with a rule |
| **Mid-tier** | Sonnet family | writes, summarizes or codes something routine from clear instructions |
| **Expensive and strong** | Opus family (or whatever is top of the line at the time) | plans, decides with incomplete information, reviews, or finds other models' mistakes |

## Step by step

| Step | Example | Type | Why |
|---|---|---|---|
| Classify | "is this email a complaint, a question or a sale?" | cheap | it picks from a few options, and mistakes are easy to catch |
| Extract | pull the name, amount and date from an invoice | cheap | the fields are fixed and a rule can validate them (valid date, amount > 0) |
| Format / convert | JSON → table, text → list | cheap | there's no reasoning, only shape |
| Summarize | summary of a meeting | mid-tier | it has to choose what matters, but the text is right there |
| Write / code routine things | reply to a customer, function with a test | mid-tier | the task is familiar and the instructions are clear |
| Plan | break the request into steps, choose the approach | expensive | a mistake here spreads to every later step |
| Decide when it's ambiguous | "should we refund this customer?" | expensive | there's little information and a wrong call costs a lot |
| Review / audit | check what the other models did | expensive | it has to find the mistakes the cheap model misses |

**Rule of thumb:** if you can write an automated test for a step's answer,
that step will probably do fine on the cheap model. If only an experienced human could tell whether it came out right,
use the expensive one.

## How to tell if it paid off

1. Run the whole task on the expensive model and measure it with `custo_tarefa.py`. That's your baseline.
2. Move only the "cheap" steps to the cheap model and measure again.
3. Compare the cost **and** the quality of the result (accuracy, rework). If quality dropped,
   move that step up one tier. Savings that cause rework aren't savings.

## In Claude Code, without writing code

- **Subagent with its own model:** in `.claude/agents/<name>.md`, the `model:` field in the header
  sets that subagent's model (e.g., `model: haiku` for a classifier).
- **Switch during the session:** the `/model` command changes the model for the conversation.
- **From the command line:** `claude -p "<request>" --model <model>` runs a single step on the model you choose.

Check which names your version of Claude Code accepts in its documentation.

## Ready-made prompt: build a simple router

Paste this into Claude Code from inside your project:

```text
I want a simple model-per-step router for this project. Before changing any file:

1. Read the project and list the tasks the agent runs today. Break each task into steps
   (classify, extract, format, summarize, write, plan, decide, review).
2. For each step, say which type of model to use (cheap, mid-tier or expensive) and why,
   following this rule: if the answer can be checked with an automated test, cheap;
   if it's a routine task with clear instructions, mid-tier; if it plans, decides in ambiguous cases or reviews, expensive.
3. Show me the table and wait for my "yes".

After the yes:
4. Create a roteador.json file with { "step": "type" } and a map { "type": "model-name" }
   that I can edit (don't make up prices; leave the model names as fields for me to check).
5. Create the subagents in .claude/agents/ for the cheap steps (one per step), each with
   the model: field set to the chosen type and a short instruction with the expected output format.
6. For each cheap step, write a simple automated check of the output (format, required field).
   If the check fails, the step moves up one tier and runs again.
7. Run one real task end to end and tell me the result and how to measure the cost with
   python3 custo_tarefa.py --projeto <this-project> --ultimas 3 --por-modelo.
Don't delete anything or change the agent's behavior beyond what I listed.
```
