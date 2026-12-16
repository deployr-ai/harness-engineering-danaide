"""Eval de specs con Inspect: un modelo escribe el spec de cada historia y lo puntuamos dos veces.

Inspect es un framework open source (MIT) para evaluar modelos de lenguaje, del UK AI Security
Institute: https://inspect.aisi.org.uk/. Una eval es un Task con tres piezas:

- dataset: las historias de Jira del README, una muestra por historia;
- solver: el pedido al modelo (system message + generate);
- scorer: dos puntajes por muestra. `forma` reutiliza la eval determinista de la clase 4
  (eval_spec.py, 0 a 100); `juez` le pasa el spec a un modelo con una rúbrica (C, P o I).

Uso (desde la raíz del repo):

    pip install inspect-ai openai            # o anthropic, google-genai, según el proveedor
    inspect eval evals/inspect_spec.py --model openai/<modelo>
    inspect eval evals/inspect_spec.py --model openai/<modelo> --limit 2       # solo dos historias
    inspect eval evals/inspect_spec.py --model openai/<a> --model-role grader=anthropic/<b>
    inspect view                             # abre los logs de ./logs en el navegador

Prueba sin clave ni costo (el modelo de prueba devuelve siempre el mismo texto):

    inspect eval evals/inspect_spec.py --model mockllm/model

El juez, si no se indica otro con --model-role grader=..., es el mismo modelo que escribe. El log
(.eval en ./logs) guarda cada pedido, cada respuesta y cada puntaje con su explicación: es el registro
de la corrida. Datos 100% sintéticos, como todo el sandbox.
"""
import sys
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Target, accuracy, mean, model_graded_qa, scorer, stderr
from inspect_ai.solver import TaskState, generate, system_message

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_spec import CHEQUEOS, UMBRAL, evaluar  # noqa: E402

PRODUCTO = (
    "Mesa de ayuda interna: cualquier persona crea un ticket; un equipo de soporte en tres niveles "
    "(1, 2 y 3) lo asigna, lo responde y lo cierra. Cada ticket tiene prioridad (baja, media, alta, "
    "urgente) y un SLA de primera respuesta y de resolución según la prioridad. Operaciones mira "
    "tickets abiertos por nivel y cumplimiento de SLA. Datos sintéticos."
)

HISTORIAS = {
    "MDA-1": "Crear y consultar tickets.",
    "MDA-2": "Asignar y responder tickets.",
    "MDA-3": "Cerrar tickets.",
    "MDA-4": "SLA por prioridad: vencimientos de primera respuesta y de resolución.",
    "MDA-5": "Escalar de nivel (1, 2 y 3).",
    "MDA-6": "SLA vencido: marcar el ticket y escalarlo.",
    "MDA-7": "Reportes para operaciones: abiertos por nivel y cumplimiento de SLA.",
}

PEDIDO = """Escribí el spec de la historia {clave}: {historia}

Producto: {producto}

El spec es un archivo Markdown con estas secciones: Contexto, Historias, Criterios de aceptación,
Fuera de alcance y Preguntas abiertas. Devolvé solo el Markdown."""

CONSTITUCION = """Sos parte de un equipo que trabaja con Spec-Driven Development.
Un spec describe el qué y el porqué, nunca el cómo: sin stack, sin rutas, sin códigos de estado ni
formatos de error (eso es del plan). Cada criterio de aceptación lleva un id R1, R2... en orden, y se
escribe en forma EARS, con el sistema como sujeto y un verbo de obligación ("When ..., the system
shall ..." o "Cuando ..., el sistema debe ..."). Si una historia necesita más de 12 criterios, se
parte en dos fases y se dice en Preguntas abiertas."""

# Lo que mira el juez: lo que la eval determinista no puede leer.
RUBRICA = """Un buen spec para esta historia:
- cubre lo que pide la historia, sin agregar funcionalidades de otras historias;
- tiene criterios verificables, sin dos criterios que se contradigan;
- deja en Fuera de alcance lo que una persona de producto esperaría ver anotado ahí;
- anota en Preguntas abiertas las decisiones de negocio que faltan (por ejemplo, horas hábiles);
- no decide nada de implementación."""

INSTRUCCIONES_JUEZ = """Leé el spec y decidí si cumple el criterio. Razoná paso a paso, citando los
ids de los criterios que te hacen dudar. Terminá con una sola línea, con este formato exacto:
GRADE: C si cumple todo, GRADE: P si cumple en parte, GRADE: I si no cumple."""


@scorer(metrics=[mean()])
def forma():
    """La eval determinista de la clase 4, de 0 a 100, sobre el spec que escribió el modelo."""

    async def score(state: TaskState, target: Target) -> Score:
        puntaje, resultados = evaluar(state.output.completion)
        nombres = {cid: desc for cid, desc, _ in CHEQUEOS}
        detalle = "; ".join(
            f"{nombres[cid]}: {'ok' if ok else 'no'} ({info})" for cid, ok, info in resultados
        )
        aprobado = "pasa" if puntaje >= UMBRAL else "no pasa"
        return Score(value=puntaje, explanation=f"{puntaje}/100, {aprobado} el umbral {UMBRAL}. {detalle}")

    return score


@scorer(metrics=[accuracy(), stderr()])
def juez():
    """Modelo como juez: C (cumple), P (en parte) o I (no cumple), con la rúbrica como criterio."""
    return model_graded_qa(instructions=INSTRUCCIONES_JUEZ, partial_credit=True)


@task
def specs():
    dataset = [
        Sample(
            id=clave,
            input=PEDIDO.format(clave=clave, historia=historia, producto=PRODUCTO),
            target=RUBRICA,
        )
        for clave, historia in HISTORIAS.items()
    ]
    return Task(
        dataset=dataset,
        solver=[system_message(CONSTITUCION), generate()],
        scorer=[forma(), juez()],
    )
