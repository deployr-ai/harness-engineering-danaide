# Plan · 001 Crear y consultar tickets (MDA-1)

Spec: [spec.md](spec.md) · Constitución: [constitution.md](../../constitution.md)

## Enfoque

Tres endpoints FastAPI (crear, consultar por id y listar) sobre una tabla `tickets` en PostgreSQL, con SQLite en los tests. Cada ticket se valida con un esquema Pydantic al entrar, se guarda con los datos tal como llegaron, y el sistema agrega el identificador, el estado Abierto, la fecha de creación y la asignación vacía. El listado ordena por prioridad y, dentro de la misma, por fecha de creación ascendente.

## Decisiones por defecto (cambialas si no te cierran)

| ID | Decisión | Por qué / alternativa descartada | Cubre |
|----|----------|----------------------------------|-------|
| D1 | Identificador UUID4 | Opaco: no se puede enumerar. Descartado: entero autoincremental | R4, R7, R8 |
| D2 | Validación con Pydantic, respuesta 422 | Estándar de FastAPI. Descartado: validar a mano y devolver 400 | R1, R2 |
| D3 | Prioridad como enumeración cerrada: `Crítica`, `Alta`, `Media`, `Baja` | Rechaza cualquier otro texto en el borde. Descartado: texto libre validado después | R2 |
| D4 | Orden del listado con un rango numérico de prioridad (Crítica 1, Alta 2, Media 3, Baja 4), luego fecha de creación ascendente y, si coinciden, un número interno de orden de inserción | Ordena en la base y no en memoria, y el desempate no depende del azar del UUID. Descartado: ordenar en Python, desempatar por id | R9 |
| D5 | Fecha de creación en UTC, asignada por el servidor, con el reloj inyectable | Los tests no dependen de la hora real. Descartado: aceptar la fecha del cliente | R4 |
| D6 | Códigos HTTP: 201 al crear, 200 al consultar y listar, 404 si el id no existe | Convención REST. Descartado: 200 con cuerpo de error | R3, R7, R8 |
| D7 | Tests de API contra SQLite, como pide la constitución | Rápidos y sin infraestructura. Descartado: PostgreSQL real en los tests, que la constitución no pide | todos |

## Lo que el spec no nombra

Cada caso tiene su test y se resuelve en la tarea indicada.

- **Dos tickets con la misma prioridad y el mismo instante.** Se listan en el orden en que se crearon. Ya está en el spec (R9). Test en T6.
- **Se envía `estado`, `asignacion` o `fecha de creación` al crear.** Se ignoran: los asigna el sistema (R4). Test en T3.
- **Prioridad con otra mayúscula o sin tilde** (`alta`, `Critica`). Se rechaza (R2). Test en T4.
- **Texto con espacios al principio y al final** (`"  Roto  "`). Se acepta y se guarda tal como llegó (R3). Si queda vacío después de recortar, se rechaza (R1). Test en T3 y T4.
- **Un identificador que no tiene forma de UUID.** Se trata como "no existe" (R8), no como error del servidor. Test en T5.

## Validación

- Comando: `pytest`.
- Cada R tiene su test, con el id en el nombre: `test_r<n>_...`. Un comando lo encuentra: `pytest -k r5`.
- Los tests prueban la API desde afuera. Los rechazos verifican también que no se guardó nada.
- La prueba de humo (T7) levanta la API con Docker Compose.
