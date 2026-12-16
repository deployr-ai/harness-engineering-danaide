# Kit de evals con Inspect (clase 5)

La rama `referencia/clase-05` suma al kit de la clase 4 una eval hecha con
[Inspect](https://inspect.aisi.org.uk/), el framework open source (licencia MIT) para evaluar modelos
de lenguaje que desarrollan el UK AI Security Institute y Meridian Labs.

| Pieza | Archivo | Qué hace |
|---|---|---|
| Eval de specs con Inspect | `evals/inspect_spec.py` | Un modelo escribe el spec de cada historia MDA-1 a MDA-7; dos scorers lo puntúan |
| Eval determinista | `evals/eval_spec.py` | La de la clase 4, sin cambios. Inspect la reutiliza como scorer `forma` |

## Cómo está armada

Una eval de Inspect es un `Task` con tres piezas:

- **Dataset:** las siete historias del README, una muestra (`Sample`) por historia.
- **Solver:** cómo se le pide al modelo. Un mensaje de sistema con las reglas del spec (sin stack,
  criterios EARS con id, como mucho 12) y `generate()`.
- **Scorers:** `forma` corre la eval determinista de la clase 4 sobre el spec que escribió el modelo
  (0 a 100, con el mismo umbral). `juez` le pasa el spec a un modelo con una rúbrica de cinco puntos
  (alcance, criterios verificables, fuera de alcance, preguntas abiertas, sin implementación) y le
  pide una nota por punto: C (cumple) vale 1, P (en parte) 0,5 e I (no cumple) 0. El total va de 0 a
  5, y la tabla muestra el promedio de cada punto: así se ve en qué falla cada modelo, no solo si
  falla. El razonamiento queda en la explicación de cada muestra.

La gate de la clase 4 evalúa los specs que escribió el grupo. Esta eval mide otra cosa: **cómo escribe
specs un modelo con estas instrucciones**. Sirve para comparar modelos con el mismo set, o para ver si
un cambio en las instrucciones mejora o empeora el resultado, como un test de regresión.

## Cómo se corre

Con un Python que ande en la terminal, desde la raíz del repo:

```bash
pip install inspect-ai openai
export OPENAI_API_KEY=...          # en PowerShell: $env:OPENAI_API_KEY = "..."
inspect eval evals/inspect_spec.py --model openai/<modelo> --limit 2
inspect view
```

Para otro proveedor, su paquete y su clave (por ejemplo `pip install anthropic` y
`ANTHROPIC_API_KEY`, con `--model anthropic/<modelo>`). `--limit 2` corre solo dos historias. Por
defecto, el juez es el mismo modelo que escribe; otro juez se elige con
`--model-role grader=<proveedor>/<modelo>`.

Sin clave y sin costo, para probar que todo corre (el modelo de prueba devuelve siempre el mismo
texto, así que `forma` da 0):

```bash
inspect eval evals/inspect_spec.py --model mockllm/model
```

`inspect view` abre en el navegador los logs de `./logs`: cada muestra con el pedido, la respuesta,
los dos puntajes y su explicación. **Sumen `logs/` al `.gitignore`**: los logs guardan todo lo que se
le mandó al modelo.

## Qué no hace

- No corre en el CI: cada corrida llama a un modelo y cuesta. Se corre a mano, cuando cambian las
  instrucciones o cuando se quiere probar otro modelo.
- El juez también se equivoca. Su puntaje es una señal para mirar la explicación, no un veredicto.
- Las claves van en variables de entorno, nunca en el repo.
