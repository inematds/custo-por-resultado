# Costo por resultado

[![Costo por resultado](guia/assets/banner-es.jpg)](https://inematds.github.io/custo-por-resultado/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

> **Nota:** la salida del script, las claves de `precos.json` y las columnas de la planilla están en portugués.

Un kit gratuito para quienes programan con Claude Code y quieren saber cuánto cuesta cada tarea que entrega el agente,
no cada token. Un script lee el historial que Claude Code ya guarda en tu computadora y muestra el costo estimado
de cada sesión (una tarea). Además incluye una planilla para convertir ese costo en precio por resultado y una guía
de qué modelo usar en cada etapa, para pagar el modelo caro solo donde hace la diferencia. Necesitas Python 3 y
el historial de Claude Code; nada sale de tu máquina.

📖 **Guía (landing + cómo usarlo):** https://inematds.github.io/custo-por-resultado/guia/es/
🎬 **Video:** próximamente, en el canal de INEMA.

## Empieza por el pedido (sin instalar nada a mano)

Abre Claude Code (o Codex) en la carpeta de uno de tus proyectos y pega:

```text
Lee el repositorio https://github.com/inematds/custo-por-resultado (README, custo_tarefa.py,
MODELO-POR-ETAPA.es.md y la planilla). Después, sin cambiar nada en mi proyecto:
1. Descarga el kit en una carpeta aparte y, desde dentro de la carpeta de este proyecto, ejecuta custo_tarefa.py con
   --aqui --ultimas 10 --por-modelo (si no lo encuentra, usa --listar-projetos y elige la carpeta de este proyecto).
2. Explícame en lenguaje sencillo cuánto costó cada tarea y cuáles fueron las más caras
   (los minutos de la tabla son conversación abierta, no trabajo).
3. Dime qué etapas de esas tareas podrían ir a un modelo más barato, siguiendo MODELO-POR-ETAPA.es.md.
4. Ayúdame a llenar la planilla de precio por resultado con una tarea real mía.
Recuerda que los precios de precos.json son de ejemplo: pídeme que los verifique en el sitio oficial antes de concluir.
Si vas a mostrarme la tabla fuera de aquí, usa --anonimo.
No instales ni cambies nada en mi proyecto antes de que yo diga que sí.
```

## Cuánto cuesta

La guía y el kit son gratis, y medir los costos no gasta IA. Necesitas tener ya Claude Code, con tu plan o cuenta. Los pedidos que pegas en la IA gastan el límite del plan; si tu cuenta paga por uso, hay cobro. Revisa el precio en el sitio oficial.

- **🧠 IA:** Explica cuánto costó cada tarea, sugiere dónde usar un modelo más barato y arma la división por etapas. Esto gasta el límite de tu plan.
- **⚙️ Programa, sin IA:** El medidor en Python lee el historial en tu computadora, suma los tokens y estima el costo. La planilla calcula precio y margen. Nada de esto gasta IA.

## Qué incluye el kit

Este kit te ayuda a saber cuánto cuesta cada tarea que entrega tu agente, gastar menos en modelos caros y ponerle precio al resultado. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Medidor de costo por tarea](custo_tarefa.py)**: lee el historial de Claude Code y muestra el costo estimado de cada conversación, el costo total y el promedio por tarea.
- **[Tabla de precios editable](precos.json)**: guarda los precios de cada modelo que se usan en el cálculo. Trae valores de ejemplo para que los revises y los cambies.
- **[Guía de modelo por etapa](MODELO-POR-ETAPA.es.md)**: muestra en qué etapas usar el modelo barato, el intermedio o el caro, con un ejemplo y el motivo de cada elección.
- **[Instrucción lista para dividir las etapas](MODELO-POR-ETAPA.es.md)**: le pide a tu IA un plan para elegir qué modelo usar en cada etapa de tu proyecto y espera a que le des el sí antes de cambiar algo.
- **[Planilla de precio por resultado](planilha-preco-por-resultado-br.csv)**: calcula el costo total, el precio sugerido y el margen (lo que te queda del precio) con los números que ingresas.

**Qué más incluye**

- **[Planilla con punto decimal](planilha-preco-por-resultado.csv)**: trae el mismo cálculo y los mismos ejemplos para quienes usan una planilla configurada en inglés.
- **[Playbook para armar el kit desde cero (en portugués)](PLAYBOOK.md)**: te enseña a armar el kit en 9 pasos, con comandos, instrucciones para la IA y soluciones a errores comunes.
- **[Pruebas del medidor](test_custo_tarefa.py)**: verifican los cálculos con un historial ficticio y comprueban que cada respuesta se cuente una sola vez.
- **[Guía de modelos en inglés y español](MODELO-POR-ETAPA.en.md)**: incluye la guía de modelo por etapa en otros dos idiomas. Este archivo corresponde a la versión en inglés.

---

## El proceso, de principio a fin

| # | Paso | Comando | Quién lo hace |
|---|---|---|---|
| 1 | Descargar el kit | `git clone https://github.com/inematds/custo-por-resultado && cd custo-por-resultado` | ⚙️ script |
| 2 | Verificar los precios | abrir `precos.json` y cambiar los valores de ejemplo por los de la página oficial del proveedor | 🧠 tú, en la sesión |
| 3 | Encontrar el proyecto | `python3 custo_tarefa.py --listar-projetos` | ⚙️ script |
| 4 | Medir las tareas | desde dentro de tu proyecto: `python3 <kit>/custo_tarefa.py --aqui --ultimas 10 --por-modelo` (o `--projeto <nome>`) | ⚙️ script |
| 5 | Guardar la medición | `python3 custo_tarefa.py --projeto <nome> --desde 2026-11-01 --csv tarefas.csv` | ⚙️ script |
| 6 | Separar las etapas | pegar el prompt de `MODELO-POR-ETAPA.es.md` en el Claude Code del proyecto | 🧠 sesión |
| 7 | Medir de nuevo | repetir el paso 4 después de mover etapas al modelo barato y comparar | ⚙️ script |
| 8 | Ponerle precio al resultado | abrir `planilha-preco-por-resultado-br.csv` (coma decimal) o la versión con punto, borrar las filas de EJEMPLO y poner tus tareas | 🧠 tú |
| 9 | Informe recurrente (opcional) | `claude -p "Ejecuta python3 custo_tarefa.py --todos --desde <fecha> --anonimo y resume las 5 tareas más caras"` | 🤖 claude -p |

## Instalación técnica

**Requisitos previos:** Python 3.9 o más reciente (solo biblioteca estándar, nada que instalar) y Claude Code ya usado
en la máquina (guarda el historial en `~/.claude/projects/<projeto>/*.jsonl`). Probado en Linux; debería funcionar igual
en macOS. En Windows, el historial está en la carpeta del usuario, en `.claude\projects`.

### Archivos

| Archivo | Qué es |
|---|---|
| `custo_tarefa.py` | lee los JSONL, agrupa por sesión, suma tokens por modelo y calcula el costo estimado |
| `precos.json` | tabla de precios **editable** (valores de EJEMPLO: verifica en el sitio oficial) |
| `planilha-preco-por-resultado-br.csv` | modelo de planilla con 3 filas de EJEMPLO y fórmulas, con `;` y coma decimal (Excel/Hojas de cálculo con configuración regional de coma decimal) |
| `planilha-preco-por-resultado.csv` | la misma planilla con `,` y punto decimal (hojas de cálculo con configuración en inglés) |
| `MODELO-POR-ETAPA.es.md` | qué tipo de modelo usar en cada etapa + prompt para armar un enrutador |
| `test_custo_tarefa.py` | pruebas con un historial ficticio |
| `PLAYBOOK.md` | cómo construir este kit desde cero (en portugués) |

### Opciones del script

```text
--listar-projetos         lista las carpetas de proyecto y cuántas sesiones tiene cada una
--aqui                    el proyecto de la carpeta actual (ejecútalo desde dentro de tu proyecto)
--projeto <nome>          carpeta del proyecto (nombre exacto o parte de él; avisa si coincide con más de uno)
--todos                   todos los proyectos
--ultimas N               solo las N tareas más recientes
--desde AAAA-MM-DD        solo a partir de esa fecha
--por-modelo              detalla entrada, salida, caché escrita y caché leída por modelo
--csv arquivo.csv         graba una fila por tarea y modelo (usa - para la pantalla)
--anonimo                 oculta el nombre del proyecto y el texto del pedido (útil para mostrárselo a alguien)
--sem-subagentes          no suma los subagentes en la tarea
--precos outro.json       usa otra tabla de precios
```

### Salida de ejemplo (ficticia)

```text
#  data              min  projeto        tarefa                                    modelo(s)              sub  tokens  custo USD
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
1  2026-11-03 09:12   34  loja-virtual   Corrija o cálculo do frete no carrinho    claude-sonnet-exemplo    0  2.1 mi       1.37
2  2026-11-03 14:40   95  loja-virtual   Crie a tela de cupons com testes          claude-opus-exemplo      2  9.8 mi       8.02
3  2026-11-04 10:05   12  loja-virtual   Classifique os 300 pedidos de suporte     claude-haiku-exemplo     0  1.2 mi       0.19
-  ----------------  ---  -------------  ----------------------------------------  ---------------------  ---  ------  ---------
TOTAL: 3 tarefa(s), 13.1 mi tokens, USD 9.58  (média USD 3.19 por tarefa)
```

### Cómo funciona por dentro

- **Columna `min`:** tiempo entre el primer y el último mensaje de la conversación (conversación abierta), no tiempo de trabajo.
  No copies ese número en `minutos_humanos` de la planilla.
- **Una sesión = una tarea.** Los archivos `*/subagents/*.jsonl` de la misma sesión entran en la cuenta (columna `sub`).
- **Sin contar doble.** Una respuesta del modelo se convierte en varias líneas en el JSONL con el mismo `usage`; el script cuenta
  cada par (`message.id`, `requestId`) una sola vez. Las líneas `<synthetic>` y las líneas corruptas se ignoran.
- **Cuatro tipos de token:** entrada (`input_tokens`), salida (`output_tokens`), caché escrita
  (`cache_creation_input_tokens`, separada en 5 min y 1 h cuando el JSONL trae el detalle) y caché leída
  (`cache_read_input_tokens`). Cada uno tiene su propio precio en `precos.json`.
- **Precio por modelo:** nombre exacto en `modelos`; si no, la primera familia contenida en el nombre (`opus`, `sonnet`,
  `haiku`…); si no, `padrao`, con un aviso al final de la tabla.
- **Suscripción:** si usas un plan mensual, el número es cuánto costaría la tarea pagando por token,
  no tu factura. Sirve para comparar tareas y para ponerle precio a lo que entregas.

### Planilla

Hoja de cálculo con coma decimal: abre `planilha-preco-por-resultado-br.csv`. Hoja de cálculo con punto decimal: la versión
sin `-br`. Usa una sola moneda: convierte el costo del script antes de pegarlo.
`custo_total = custo_ia + minutos/60 × valor_hora` · `preco_sugerido = valor_entregue × fatia_do_valor` ·
`margem = (precio − custo_total) / precio`. Las 3 filas son **ejemplo ficticio**: bórralas y pon las tuyas.

### Pruebas

```bash
python3 -m unittest -v test_custo_tarefa
```

Cubren: respuesta repetida en varias líneas contada una sola vez, línea `<synthetic>` y línea corrupta ignoradas,
precio por familia y caché de 1 h, subagente sumado en la tarea (y excluido con `--sem-subagentes`), modelo sin
precio que cae en `padrao`, y la línea de comandos con `--ultimas`, `--anonimo` y `--csv -`.

## Tres visiones

- **Roadmap (entender):** la [guía](https://inematds.github.io/custo-por-resultado/guia/es/).
- **Playbook (construir desde cero):** [PLAYBOOK.md](PLAYBOOK.md) (en portugués).
- **Kit (usar ahora):** este repositorio.

## Licencia

MIT. Contenido gratuito de [INEMA.CLUB](https://inema.club).
