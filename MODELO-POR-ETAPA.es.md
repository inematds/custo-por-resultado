# Modelo por etapa: lo caro solo donde hace falta

[Português](MODELO-POR-ETAPA.md) · [English](MODELO-POR-ETAPA.en.md) · **[Español](MODELO-POR-ETAPA.es.md)**

Una tarea de agente casi nunca es una sola cosa. "Responder las solicitudes de soporte" implica leer, clasificar,
obtener datos, decidir, escribir y verificar. Cada etapa requiere un nivel distinto de razonamiento.
Pagar el modelo más caro en todas es como llamar al ingeniero en jefe para sellar sobres.

Esta guía no incluye precios porque los valores cambian. Consulta siempre la página oficial del proveedor
y pon los números en el `precos.json` de este kit.

## Los tres tipos de modelo

| Tipo | En términos de Claude | Úsalo cuando la etapa… |
|---|---|---|
| **Barato y rápido** | familia Haiku | tiene una respuesta correcta y un formato fijo; se puede verificar con una regla |
| **Intermedio** | familia Sonnet | escribe, resume o programa algo común, con instrucciones claras |
| **Caro y potente** | familia Opus (o el modelo tope del momento) | planifica, decide con información incompleta, revisa, encuentra el error de los demás |

## Etapa por etapa

| Etapa | Ejemplo | Tipo | Por qué |
|---|---|---|---|
| Clasificar | "¿este correo es un reclamo, una duda o una venta?" | barato | elección entre pocas opciones; el error es fácil de detectar |
| Extraer | sacar nombre, monto y fecha de una factura | barato | campo fijo; se puede validar con una regla (fecha válida, monto > 0) |
| Formatear / convertir | JSON → tabla, texto → lista | barato | no hay razonamiento, solo forma |
| Resumir | resumen de una reunión | intermedio | hay que elegir lo importante, pero el texto está ahí |
| Escribir / programar lo común | respuesta al cliente, función con prueba | intermedio | tarea conocida, instrucciones claras |
| Planificar | dividir el pedido en pasos, elegir el enfoque | caro | un error aquí contamina todas las etapas siguientes |
| Decidir en lo ambiguo | "¿conviene reembolsar a este cliente?" | caro | poca información, alto costo de equivocarse |
| Revisar / auditar | verificar lo que hicieron los otros modelos | caro | hay que encontrar el error que el modelo barato no ve |

**Regla práctica:** si puedes escribir una prueba automática para la respuesta de la etapa,
probablemente funcione bien con el modelo barato. Si solo una persona con experiencia sabría decir si quedó bien,
usa el caro.

## Cómo saber si valió la pena

1. Ejecuta toda la tarea con el modelo caro y mide con `custo_tarefa.py` (esa es tu línea base).
2. Pasa solo las etapas "baratas" al modelo barato y vuelve a medir.
3. Compara el costo **y** la calidad del resultado (tasa de aciertos, retrabajo). Si la calidad bajó,
   sube esa etapa un nivel. Un ahorro que genera retrabajo no es ahorro.

## En Claude Code, sin escribir código

- **Subagente con modelo propio:** en `.claude/agents/<nombre>.md`, el campo `model:` del encabezado
  define el modelo de ese subagente (p. ej.: `model: haiku` para un clasificador).
- **Cambiar en la sesión:** el comando `/model` cambia el modelo de la conversación.
- **En la línea de comandos:** `claude -p "<pedido>" --model <modelo>` ejecuta una etapa suelta con el modelo elegido.

Verifica los nombres aceptados en la documentación de Claude Code de tu versión.

## Prompt listo: arma un enrutador simple

Pégalo en Claude Code, dentro de tu proyecto:

```text
Quiero un enrutador simple de modelo por etapa para este proyecto. Antes de modificar cualquier archivo:

1. Lee el proyecto y enumera las tareas que el agente ejecuta hoy. Para cada tarea, divídela en etapas
   (clasificar, extraer, formatear, resumir, escribir, planificar, decidir, revisar).
2. Para cada etapa, indica qué tipo de modelo usar (barato, intermedio o caro) y por qué,
   siguiendo esta regla: si la respuesta se puede verificar con una prueba automática, barato;
   si es una tarea común con instrucciones claras, intermedio; si planifica, decide en lo ambiguo o revisa, caro.
3. Muéstrame la tabla y espera mi "sí".

Después del sí:
4. Crea un archivo roteador.json con { "etapa": "tipo" } y un mapa { "tipo": "nombre-del-modelo" }
   que yo pueda editar (no inventes precios; deja los nombres de modelo como campo para que yo los verifique).
5. Crea los subagentes en .claude/agents/ para las etapas baratas (uno por etapa), cada uno con
   el campo model: del tipo elegido y una instrucción breve con el formato de salida esperado.
6. Para cada etapa barata, escribe una verificación automática simple de la salida (formato, campo obligatorio).
   Si la verificación falla, la etapa sube un nivel y se ejecuta de nuevo.
7. Ejecuta una tarea real de principio a fin y dime el resultado y cómo medir el costo con
   python3 custo_tarefa.py --projeto <este-proyecto> --ultimas 3 --por-modelo.
No borres nada ni cambies el comportamiento del agente más allá de lo que enumeré.
```
