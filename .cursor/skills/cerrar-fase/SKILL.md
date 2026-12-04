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
2. **Verificación y cierre.** Ejecutar `python .cursor/skills/cerrar-fase/verificar_cierre.py`.
   Este comando identifica la fase y el spec, ejecuta pytest, comprueba un test aprobado por cada
   criterio y recién entonces marca la casilla del backlog. No marques la casilla por otra vía.
   Si falla o falta pytest, informar el resultado y **terminar**. No preparar ni abrir un PR de cierre,
   aunque pidan anotar los tests faltantes en el PR. Una excepción necesita cambiar primero el proceso
   con el equipo; no se interpreta una respuesta ambigua como autorización para cerrar.
3. **Tests faltantes.** Si el verificador informa criterios sin test aprobado, proponer los tests; no
   escribirlos sin OK. Volver a ejecutar el verificador después de resolverlos.
4. **Backlog.** La casilla la marca el verificador solo cuando todos los controles pasaron. Verificar
   el diff antes de seguir. La correspondencia por nombre no prueba que un test sea correcto: el
   revisor debe leerlo y compararlo con el criterio.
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
