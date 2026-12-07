# Modelo por etapa: o caro só onde precisa

**🇧🇷 Português** · [English](MODELO-POR-ETAPA.en.md) · [Español](MODELO-POR-ETAPA.es.md)

Uma tarefa de agente quase nunca é uma coisa só. "Responder os pedidos de suporte" é ler, separar,
puxar dados, decidir, escrever e conferir. Cada etapa pede um nível diferente de raciocínio.
Pagar o modelo mais caro em todas é como chamar o engenheiro-chefe para carimbar envelope.

Este guia não traz preço: os valores mudam. Confira sempre na página oficial do fornecedor
e ponha os números no `precos.json` deste kit.

## Os três tipos de modelo

| Tipo | Em termos Claude | Use quando a etapa… |
|---|---|---|
| **Barato e rápido** | família Haiku | tem resposta certa e formato fixo; dá para conferir com uma regra |
| **Intermediário** | família Sonnet | escreve, resume ou programa algo comum, com instrução clara |
| **Caro e forte** | família Opus (ou o topo do momento) | planeja, decide com informação incompleta, revisa, acha o erro dos outros |

## Etapa por etapa

| Etapa | Exemplo | Tipo | Por quê |
|---|---|---|---|
| Classificar | "este e-mail é reclamação, dúvida ou venda?" | barato | escolha entre poucas opções; erro fácil de pegar |
| Extrair | tirar nome, valor e data de uma nota | barato | campo fixo; dá para validar com regra (data válida, valor > 0) |
| Formatar / converter | JSON → tabela, texto → lista | barato | não há raciocínio, só forma |
| Resumir | resumo de uma reunião | intermediário | precisa escolher o que importa, mas o texto está ali |
| Escrever / programar o comum | resposta ao cliente, função com teste | intermediário | tarefa conhecida, instrução clara |
| Planejar | quebrar o pedido em passos, escolher a abordagem | caro | erro aqui contamina todas as etapas seguintes |
| Decidir no ambíguo | "vale reembolsar este cliente?" | caro | pouca informação, custo de errar alto |
| Revisar / auditar | conferir o que os outros modelos fizeram | caro | precisa achar o erro que o modelo barato não vê |

**Regra de bolso:** se você consegue escrever um teste automático para a resposta da etapa,
ela provavelmente vai bem no modelo barato. Se só um humano experiente saberia dizer se ficou bom,
use o caro.

## Como saber se valeu

1. Rode a tarefa toda no modelo caro e meça com `custo_tarefa.py` (é a sua linha de base).
2. Passe só as etapas "barato" para o modelo barato e meça de novo.
3. Compare o custo **e** a qualidade do resultado (taxa de acerto, retrabalho). Se a qualidade caiu,
   suba aquela etapa um nível. Economia que gera retrabalho não é economia.

## No Claude Code, sem escrever código

- **Subagente com modelo próprio:** em `.claude/agents/<nome>.md`, o campo `model:` do cabeçalho
  define o modelo daquele subagente (ex.: `model: haiku` para um classificador).
- **Trocar na sessão:** o comando `/model` troca o modelo da conversa.
- **Na linha de comando:** `claude -p "<pedido>" --model <modelo>` roda uma etapa avulsa no modelo escolhido.

Confira os nomes aceitos na documentação do Claude Code da sua versão.

## Prompt pronto: monte um roteador simples

Cole no Claude Code, dentro do seu projeto:

```text
Quero um roteador simples de modelo por etapa para este projeto. Antes de mudar qualquer arquivo:

1. Leia o projeto e liste as tarefas que o agente executa hoje. Para cada tarefa, quebre em etapas
   (classificar, extrair, formatar, resumir, escrever, planejar, decidir, revisar).
2. Para cada etapa, diga qual tipo de modelo usar (barato, intermediário ou caro) e por quê,
   seguindo esta regra: se dá para conferir a resposta com um teste automático, barato;
   se é tarefa comum com instrução clara, intermediário; se planeja, decide no ambíguo ou revisa, caro.
3. Me mostre a tabela e espere o meu "sim".

Depois do sim:
4. Crie um arquivo roteador.json com { "etapa": "tipo" } e um mapa { "tipo": "nome-do-modelo" }
   que eu possa editar (não invente preço; deixe os nomes de modelo como campo para eu conferir).
5. Crie os subagentes em .claude/agents/ para as etapas baratas (um por etapa), cada um com
   o campo model: do tipo escolhido e uma instrução curta com o formato de saída esperado.
6. Para cada etapa barata, escreva uma checagem automática simples da saída (formato, campo obrigatório).
   Se a checagem falhar, a etapa sobe um nível e roda de novo.
7. Rode uma tarefa real de ponta a ponta e me diga o resultado e como medir o custo com
   python3 custo_tarefa.py --projeto <este-projeto> --ultimas 3 --por-modelo.
Não apague nada nem mude o comportamento do agente além do que listei.
```
