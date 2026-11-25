# Plan de implementación — MDA-1 Crear y consultar tickets

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md).

## A. Enfoque

MDA-1 se implementa como una API FastAPI sobre Python 3.12, con módulos separados por responsabilidad: rutas HTTP, schemas de validación (Pydantic), servicio de tickets con las reglas de negocio y un repositorio en memoria detrás de una interfaz. La configuración entra por variables de entorno, sin valores de secretos en el repositorio. Las pruebas son con pytest y el cliente de prueba de FastAPI, llamando a la API desde afuera. Las rutas propuestas son `POST /tickets` (R1), `GET /tickets/{id}` (R2) y `GET /tickets` (R3). R5 se cumple con dos endpoints distintos, cada uno con sus propios tests. La persistencia es en memoria durante la ejecución del proceso. PostgreSQL queda para una fase posterior, y ese desvío de la constitución queda registrado en la decisión D1.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | Repositorio en memoria detrás de una interfaz, válido durante la ejecución del proceso. | Lo confirmó el responsable técnico para esta fase. Mantiene el alcance mínimo y deja el cambio a PostgreSQL aislado en el repositorio. Desvío de la constitución, pendiente de revisión humana. | PostgreSQL desde MDA-1, que sobreviviría reinicios y obligaría a configurar Docker Compose en esta fase. | R4 |
| D2 | IDs UUID generados por el servidor. | Un identificador no secuencial no revela cuántos tickets existen. Es un valor técnico que no depende del negocio. | Entero incremental. | R1, R2 |
| D3 | `POST /tickets` devuelve 201 con el ticket creado en el cuerpo. | Permite al cliente conocer el ID sin una segunda consulta. Confirmar con Martín, porque la pregunta abierta del spec sigue sin respuesta. | Devolver solo un acuse sin el ticket. | R1 |
| D4 | Consultar un ticket inexistente devuelve 404. | Es el código HTTP estándar para un recurso que no existe. | Devolver 200 con cuerpo vacío. | R2 |
| D5 | Listar sin tickets devuelve 200 con una lista vacía. | Una lista vacía es un resultado válido, no un error. | Devolver 404. | R3 |
| D6 | Datos inválidos al crear devuelven 422 y no persisten nada. | FastAPI y Pydantic validan la entrada antes de llegar al servicio. La constitución exige validar entradas. | Aceptar la entrada y limpiar después. | R1 |
| D7 | Sin filtros, orden configurable ni paginación en MDA-1. El orden es por fecha de creación ascendente, con desempate por ID. | Es el mínimo que hace determinístico el listado. Los filtros no están en el spec. | Orden por última modificación. | R3 |
| D8 (PROVISORIA, pendiente de confirmación de Martín) | Contrato mínimo del ticket. Al crear, `titulo` (texto no vacío) es obligatorio y `descripcion` (texto) es opcional. La respuesta incluye `id` (UUID), `titulo` y `descripcion`. Se usa para desbloquear T2 mientras Martín responde. No se escribe en el spec. Si Martín define otros campos, D8 y los tests de T2 se reemplazan. | Ningún campo está definido en el spec, así que es una decisión técnica provisoria y no un requisito. | Esperar la respuesta de Martín antes de escribir T2. | R1, R2, R3 |

## C. Lo que el spec no contempla

Cada punto indica si requiere consulta humana o si puede resolverse como decisión técnica por defecto.

1. **Campos del ticket y obligatoriedad.** El spec no nombra ningún campo. Si faltan datos al crear, la respuesta es 422 (D6). Qué campos son obligatorios es una decisión de producto de Martín. **Requiere consulta humana.** Test propuesto: `test_r1_rechaza_creacion_sin_campos_obligatorios`.
2. **Campos devueltos por R2 y R3.** No están definidos. **Requiere consulta humana.** Mientras tanto, la respuesta incluye los campos de creación más el ID.
3. **Uso del listado por operaciones.** Sofía debe confirmar si la primera vista de operaciones es el listado de MDA-1 o los reportes de MDA-7. **Requiere consulta humana.** No bloquea la implementación.
4. **Orden ante creaciones simultáneas.** Dos tickets creados en el mismo instante no tienen un orden definido. **Puede resolverse como decisión técnica por defecto** (D7). Test propuesto: `test_r3_lista_tickets_en_orden_de_creacion`.
5. **Retención tras reinicio.** El spec no lo define. Por D1, los tickets se pierden al reiniciar el proceso. **Requiere consulta humana** antes de la fase de persistencia.
6. **Identificador inexistente en formato inválido.** Un ID que no es UUID, por ejemplo `abc`. **Puede resolverse como decisión técnica por defecto:** 404, igual que un ID inexistente. Test propuesto: `test_r2_id_con_formato_invalido_devuelve_404`.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R5` tiene al menos un test con nombre `test_rN_...`. Los criterios con varias condiciones se verifican por separado. Por ejemplo, R1 comprueba que la creación válida devuelve 201 y que la inválida devuelve 422 sin persistir.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, y debe quedar en verde.
- **Cobertura de código.** La constitución no fija un porcentaje mínimo. Se reporta con pytest-cov. El umbral de 80% es una propuesta que requiere confirmación.
- **Calidad y seguridad.** La constitución no define linter ni chequeo de tipos. Se propone ruff y mypy como decisión a confirmar. No hay secretos en el repositorio, `.env` no se versiona y solo se usan datos sintéticos.
- **Ausencia de regresiones.** Cada tarea se valida con la suite completa antes de marcarse como completada.
