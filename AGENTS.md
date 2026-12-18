# AGENTS.md

## Qué es

Mesa de Ayuda: API de tickets de soporte con SLA y escalamiento. Los acuerdos del proyecto
(misión, stack, calidad, seguridad, forma de trabajo) están en [constitution.md](constitution.md):
leela antes de proponer cambios.

## Dónde está cada cosa

| Ruta | Qué es | Cuándo leerlo |
| --- | --- | --- |
| `specs/backlog.md` | Orden de las fases (`MDA-n`) | Al arrancar o cerrar una fase |
| `specs/NNN-<tema>/spec.md` | Criterios `R<n>` de la fase | Antes de tocar código de la fase |
| `specs/NNN-<tema>/plan.md`, `tasks.md` | Decisiones y tareas `T<n>` con su test | Antes de cada tarea |
| `app/` | La API (FastAPI + SQLAlchemy) | Al implementar una tarea |
| `tests/` | pytest; fixture `cliente` en `conftest.py` | Al escribir el test de una tarea |
| `.claude/skills/` | Skills `siguiente-fase` y `cerrar-fase` | Al empezar o cerrar una fase |
| `.claude/agents/` | Subagente `revisor` | Antes de abrir un PR |
| `.claude/hooks/`, `.claude/settings.json` | Hook `spec_primero`: frena editar código fuera de una rama `MDA-n` o sin su spec | Si un `Write`/`Edit` aparece bloqueado |
| `docs/` | Material de la cursada (MCP de GitHub) | Si hace falta |

## Cómo se corre

- Base para los tests locales: `docker compose up -d db` (Postgres en `localhost:5432`).
- Tests (Windows, con el venv): `.venv/Scripts/python -m pytest -q`
- Tests en el contenedor: `docker compose exec api pytest`
- App completa: `docker compose up --build` (Swagger en http://localhost:8000/docs).
- Lint: no hay lint configurado.

## Cómo trabajamos

- Una rama por fase desde `main`: `MDA-n-<tema>` (ej. `MDA-1-tickets`).
- Por tarea: test primero, verlo fallar, código, verde. Un commit por tarea:
  `MDA-n T<k>: <qué hace, en presente>`.
- Cada test se llama `test_r<n>_<qué verifica>`, con el `R<n>` del criterio que cubre.
- Antes del PR: correr el subagente `revisor` y después `/cerrar-fase`.
- El PR va al `main` **del fork** (`eromero-ultraip/harness-engineering-danaide-grupo-06`),
  no al repo de la cursada. Lo revisa y mergea otra persona del grupo; el agente no mergea.

## Qué no se toca

- `constitution.md`: solo con acuerdo del equipo.
- La casilla de `specs/backlog.md`: la marca `verificar_cierre.py`, nunca a mano.
- El spec de una fase ya aprobada sin avisar al equipo.
- `.env`, secretos y credenciales: nunca al repo.
