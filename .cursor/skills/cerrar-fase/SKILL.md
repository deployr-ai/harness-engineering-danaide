---
name: cerrar-fase
description: Cierra la fase en curso. Verifica que cada criterio R<n> del spec tenga su test y que los tests pasen, marca la casilla en specs/backlog.md, arma el PR con la tabla de trazabilidad y propone el replanning. Usar cuando el equipo dice "cerrá la fase", "armá el PR" o "terminamos MDA-n".
disable-model-invocation: true
---

# Cerrar fase

Lleva una fase terminada hasta el PR. **No mergea**: el merge lo hace una persona del grupo después
de revisar.

> Ajustar al repo del grupo: comando de tests, nombre de los tests y carpeta de specs.

## Pasos

1. **Fase.** Sacar la historia `MDA-n` del nombre de la rama y buscar su spec en
   `specs/*/spec.md`. Si no hay spec, frenar: sin spec no hay fase que cerrar.
2. **Trazabilidad.** Listar los criterios `R<n>` del spec y buscar en `tests/` un test por cada uno
   (`test_r<n>_...`). Armar la tabla:

   | Criterio | Test | Estado |
   |---|---|---|
   | R1 | `tests/test_x.py::test_r1_...` | ok |
   | R2 | — | **falta** |

   Si falta alguno, mostrar la tabla y **frenar**. Proponer el test que falta; no escribirlo sin OK.
3. **Tests.** Correr el comando de tests del `AGENTS.md` del repo (si no está, preguntar cuál es y
   sugerir sumarlo). Si hay tests en rojo, frenar y mostrar cuáles.
4. **Backlog.** Marcar la casilla de la fase en `specs/backlog.md` (`- [x]`) en esta misma rama.
5. **PR.** Escribir el cuerpo del PR:
   - historia y link al spec;
   - la tabla de trazabilidad;
   - decisiones y desvíos: lo que el código descubrió y el spec no decía, y qué se hizo (reintentar,
     replanear o escalar);
   - qué tiene que mirar quien revisa.

   Con `gh` disponible: `gh pr create --base main --title "MDA-n: <título>" --body-file <archivo>`,
   **contra el main del fork**, no contra el repo de la cursada. Si no, mostrar el cuerpo para
   pegarlo.
6. **Replanning.** Releer las fases que siguen en el backlog y proponer cambios de orden o de tamaño,
   con una línea de por qué. No cambiar el backlog sin OK del equipo.
