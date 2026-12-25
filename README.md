# Custo por resultado

[![Custo por resultado](guia/assets/banner.jpg)](https://inematds.github.io/custo-por-resultado/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Um kit grátis para quem programa com o Claude Code e quer saber quanto custa cada tarefa que o agente entrega,
não cada token. Um script lê o histórico que o Claude Code já grava no seu computador e mostra o custo estimado
de cada sessão (uma tarefa). Junto vêm uma planilha para transformar esse custo em preço por resultado e um guia
de qual modelo usar em cada etapa, para pagar o modelo caro só onde ele faz diferença. Precisa de Python 3 e
do histórico do Claude Code; nada sai da sua máquina.

📖 **Guia (landing + como usar):** https://inematds.github.io/custo-por-resultado/guia/
🎬 **Vídeo:** em breve, no canal do INEMA.

## Comece pelo pedido (sem instalar nada à mão)

Abra o Claude Code (ou o Codex) na pasta de um projeto seu e cole:

```text
Leia o repositório https://github.com/inematds/custo-por-resultado (README, custo_tarefa.py,
MODELO-POR-ETAPA.md e a planilha). Depois, sem mudar nada no meu projeto:
1. Baixe o kit numa pasta separada e, de dentro da pasta deste projeto, rode o custo_tarefa.py com
   --aqui --ultimas 10 --por-modelo (se não achar, use --listar-projetos e escolha a pasta deste projeto).
2. Me explique em linguagem simples quanto custou cada tarefa e quais foram as mais caras
   (os minutos da tabela são conversa aberta, não trabalho).
3. Diga quais etapas dessas tarefas poderiam ir para um modelo mais barato, seguindo o MODELO-POR-ETAPA.md.
4. Me ajude a preencher a planilha de preço por resultado com uma tarefa real minha.
Lembre que os preços do precos.json são exemplo: me peça para conferir no site oficial antes de concluir.
Se for me mostrar a tabela fora daqui, use --anonimo.
Não instale nem mude nada no meu projeto antes do meu sim.
```

## Quanto custa

O guia e o kit são grátis, e medir os custos não gasta IA. Você precisa já ter o Claude Code, com seu plano ou conta. Os pedidos que você cola na IA gastam o limite do plano; se a sua conta paga por uso, há cobrança. Confira o preço no site oficial.

- **🧠 IA:** Explica quanto custou cada tarefa, sugere onde usar modelo mais barato e monta a divisão por etapas. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** O medidor em Python lê o histórico no seu computador, soma os tokens e estima o custo. A planilha calcula preço e margem. Nada disso gasta IA.

## O que vem no kit

Este kit serve para você saber quanto custa cada tarefa que o seu agente entrega, gastar menos com modelos caros e chegar a um preço pelo resultado. Para isso, você recebe:

**As peças principais**

- **[Medidor de custo por tarefa](custo_tarefa.py)**: lê o histórico do Claude Code e mostra o custo estimado de cada conversa, com total e média por tarefa.
- **[Tabela de preços editável](precos.json)**: guarda o preço de cada tipo de modelo usado na conta; vem com valores de exemplo para você conferir e trocar.
- **[Guia de modelo por etapa](MODELO-POR-ETAPA.md)**: mostra em quais etapas usar o modelo barato, o intermediário ou o caro, com exemplo e motivo.
- **[Pedido pronto para dividir as etapas](MODELO-POR-ETAPA.md)**: pede à sua IA um plano de qual modelo usar em cada etapa do seu projeto e espera o seu sim antes de mudar algo.
- **[Planilha de preço por resultado](planilha-preco-por-resultado-br.csv)**: calcula custo total, preço sugerido e margem (o que sobra do preço) com os números que você preenche.

**O que vem junto**

- **[Planilha com ponto decimal](planilha-preco-por-resultado.csv)**: traz a mesma conta e os mesmos exemplos para quem usa planilha configurada em inglês.
- **[Playbook para construir do zero](PLAYBOOK.md)**: ensina a montar o kit em 9 passos, com comandos, pedidos para a IA e correção dos erros comuns.
- **[Testes do medidor](test_custo_tarefa.py)**: confere as contas com um histórico fictício, incluindo não somar a mesma resposta duas vezes.
- **[Guia de modelos em inglês e espanhol](MODELO-POR-ETAPA.en.md)**: traz o guia de modelo por etapa em outros dois idiomas; este é o arquivo em inglês.

---

## O processo, do início ao fim

| # | Passo | Comando | Quem faz |
|---|---|---|---|
| 1 | Baixar o kit | `git clone https://github.com/inematds/custo-por-resultado && cd custo-por-resultado` | ⚙️ script |
| 2 | Conferir os preços | abrir `precos.json` e trocar os valores de exemplo pelos da página oficial do fornecedor | 🧠 você, na sessão |
| 3 | Achar o projeto | `python3 custo_tarefa.py --listar-projetos` | ⚙️ script |
| 4 | Medir as tarefas | de dentro do seu projeto: `python3 <kit>/custo_tarefa.py --aqui --ultimas 10 --por-modelo` (ou `--projeto <nome>`) | ⚙️ script |
| 5 | Guardar a medição | `python3 custo_tarefa.py --projeto <nome> --desde 2026-11-01 --csv tarefas.csv` | ⚙️ script |
| 6 | Separar as etapas | colar o prompt do `MODELO-POR-ETAPA.md` no Claude Code do projeto | 🧠 sessão |
| 7 | Medir de novo | repetir o passo 4 depois de mover etapas para o modelo barato e comparar | ⚙️ script |
| 8 | Dar preço ao resultado | abrir `planilha-preco-por-resultado-br.csv` (vírgula decimal) ou a versão com ponto, apagar as linhas de EXEMPLO e pôr as suas tarefas | 🧠 você |
| 9 | Relatório recorrente (opcional) | `claude -p "Rode python3 custo_tarefa.py --todos --desde <data> --anonimo e resuma as 5 tarefas mais caras"` | 🤖 claude -p |

## Instalação técnica

**Pré-requisitos:** Python 3.9 ou mais novo (só biblioteca padrão, nada para instalar) e o Claude Code já usado
na máquina (ele grava o histórico em `~/.claude/projects/<projeto>/*.jsonl`). Testado em Linux; deve rodar igual
no macOS. No Windows, o histórico fica na pasta do usuário, em `.claude\projects`.

### Arquivos

| Arquivo | O que é |
|---|---|
| `custo_tarefa.py` | lê os JSONL, agrupa por sessão, soma tokens por modelo e calcula o custo estimado |
| `precos.json` | tabela de preços **editável** (valores de EXEMPLO: confira no site oficial) |
| `planilha-preco-por-resultado-br.csv` | modelo de planilha com 3 linhas de EXEMPLO e fórmulas, com `;` e vírgula decimal (Excel/Planilhas em português) |
| `planilha-preco-por-resultado.csv` | a mesma planilha com `,` e ponto decimal (planilhas em inglês) |
| `MODELO-POR-ETAPA.md` | qual tipo de modelo em cada etapa + prompt para montar um roteador |
| `test_custo_tarefa.py` | testes com um histórico fictício |
| `PLAYBOOK.md` | como construir este kit do zero |

### Opções do script

```text
--listar-projetos         lista as pastas de projeto e quantas sessões cada uma tem
--aqui                    o projeto da pasta atual (rode de dentro do seu projeto)
--projeto <nome>          pasta do projeto (nome exato ou parte dele; avisa se casar com mais de um)
--todos                   todos os projetos
--ultimas N               só as N tarefas mais recentes
--desde AAAA-MM-DD        só a partir dessa data
--por-modelo              detalha entrada, saída, cache escrito e cache lido por modelo
--csv arquivo.csv         grava uma linha por tarefa e modelo (use - para a tela)
--anonimo                 esconde o nome do projeto e o texto do pedido (bom para mostrar a alguém)
--sem-subagentes          não soma os subagentes na tarefa
--precos outro.json       usa outra tabela de preços
```

### Saída de exemplo (fictícia)

```text
#  data              min  projeto        tarefa                                    modelo(s)              sub  tokens  custo USD
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
1  2026-11-03 09:12   34  loja-virtual   Corrija o cálculo do frete no carrinho    claude-sonnet-exemplo    0  2.1 mi       1.37
2  2026-11-03 14:40   95  loja-virtual   Crie a tela de cupons com testes          claude-opus-exemplo      2  9.8 mi       8.02
3  2026-11-04 10:05   12  loja-virtual   Classifique os 300 pedidos de suporte     claude-haiku-exemplo     0  1.2 mi       0.19
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
TOTAL: 3 tarefa(s), 13.1 mi tokens, USD 9.58  (média USD 3.19 por tarefa)
```

### Como funciona por dentro

- **Coluna `min`:** tempo entre a primeira e a última mensagem da conversa (conversa aberta), não tempo de trabalho.
  Não copie esse número para `minutos_humanos` da planilha.
- **Uma sessão = uma tarefa.** Os arquivos `*/subagents/*.jsonl` da mesma sessão entram na conta (coluna `sub`).
- **Sem contar em dobro.** Uma resposta do modelo vira várias linhas no JSONL com o mesmo `usage`; o script conta
  cada par (`message.id`, `requestId`) uma vez só. Linhas `<synthetic>` e linhas quebradas são ignoradas.
- **Quatro tipos de token:** entrada (`input_tokens`), saída (`output_tokens`), cache escrito
  (`cache_creation_input_tokens`, separado em 5 min e 1 h quando o JSONL traz o detalhe) e cache lido
  (`cache_read_input_tokens`). Cada um tem preço próprio no `precos.json`.
- **Preço por modelo:** nome exato em `modelos`; senão a primeira família contida no nome (`opus`, `sonnet`,
  `haiku`…); senão `padrao`, com aviso no fim da tabela.
- **Assinatura:** se você usa um plano mensal, o número é quanto a tarefa custaria pagando por token,
  não a sua fatura. Serve para comparar tarefas e para dar preço ao que você entrega.

### Planilha

Planilha em português (vírgula decimal): abra `planilha-preco-por-resultado-br.csv`. Planilha em inglês: a versão
sem `-br`. Use uma moeda só: converta o custo do script antes de colar.
`custo_total = custo_ia + minutos/60 × valor_hora` · `preco_sugerido = valor_entregue × fatia_do_valor` ·
`margem = (preço − custo_total) / preço`. As 3 linhas são **exemplo fictício**: apague e ponha as suas.

### Testes

```bash
python3 -m unittest -v test_custo_tarefa
```

Cobrem: resposta repetida em várias linhas contada uma vez, linha `<synthetic>` e linha quebrada ignoradas,
preço por família e cache de 1 h, subagente somado na tarefa (e fora com `--sem-subagentes`), modelo sem
preço caindo no `padrao`, e a linha de comando com `--ultimas`, `--anonimo` e `--csv -`.

## Três visões

- **Roadmap (entender):** o [guia](https://inematds.github.io/custo-por-resultado/guia/).
- **Playbook (construir do zero):** [PLAYBOOK.md](PLAYBOOK.md).
- **Kit (usar agora):** este repositório.

## Licença

MIT. Conteúdo grátis do [INEMA.CLUB](https://inema.club).
