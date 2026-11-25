# Tareas — MDA-1 Crear y consultar tickets

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, pausa para aprobación humana, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-1 Tn: descripción`.

Estimaciones en horas, de referencia.

## T1 — Estructura del proyecto, configuración y pytest

- **Descripción.** Crear la estructura del paquete, las dependencias (FastAPI, pydantic, pytest, httpx, pytest-cov), la configuración por variables de entorno y la configuración de pytest. Sin datos ni secretos reales.
- **Criterios R<n>.** Ninguno. Es base técnica.
- **Dependencias.** Ninguna.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_app_es_una_aplicacion_fastapi`: `create_app()` devuelve una instancia de FastAPI.
  - `test_config_lee_variables_de_entorno`: la configuración toma sus valores del entorno y no contiene secretos fijos.

- [x] T1 — Estructura del proyecto, configuración y pytest.

## T2 — R1: crear ticket

- **Descripción.** `POST /tickets` crea un ticket con ID UUID y devuelve 201 con el ticket. Datos inválidos devuelven 422 y no persisten nada.
- **Criterios R<n>.** R1, R4 (parcial: el ticket queda disponible durante la ejecución).
- **Dependencias.** T1.
- **Estimación.** 3 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_crea_ticket_y_devuelve_201_con_id`: la respuesta es 201 y el cuerpo incluye un UUID.
  - `test_r1_rechaza_creacion_sin_campos_obligatorios`: 422. Usa el contrato provisorio D8 (plan.md).
  - `test_r1_rechaza_titulo_vacio`: 422 con título vacío. Usa D8.
  - `test_r1_rechazo_no_persiste_ticket`: diferido desde T2 y completado en T4. Tras un 422, el listado sigue vacío.

- [x] T2 — R1: crear ticket. Cerrada en T4 con `test_r1_rechazo_no_persiste_ticket`.

## T3 — R2: obtener ticket por ID

- **Descripción.** `GET /tickets/{id}` devuelve el ticket creado. Si el ID no existe o no tiene formato UUID, devuelve 404.
- **Criterios R<n>.** R2.
- **Dependencias.** T2.
- **Estimación.** 2 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r2_devuelve_ticket_existente`: la respuesta es 200 con el mismo ID y los datos creados.
  - `test_r2_id_inexistente_devuelve_404`: un UUID válido que no existe devuelve 404.
  - `test_r2_id_con_formato_invalido_devuelve_404`: el valor `abc` devuelve 404.

- [x] T3 — R2: obtener ticket por ID.

## T4 — R3: listar tickets

- **Descripción.** `GET /tickets` devuelve la lista de tickets en orden de creación. Sin tickets, devuelve una lista vacía con 200.
- **Criterios R<n>.** R3.
- **Dependencias.** T2.
- **Estimación.** 2 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r3_lista_vacia_devuelve_200_con_lista_vacia`: 200 y `[]`.
  - `test_r3_lista_todos_los_tickets_creados`: la lista incluye cada ticket creado.
  - `test_r3_lista_tickets_en_orden_de_creacion`: el orden es por fecha de creación con desempate por ID.

- [x] T4 — R3: listar tickets.

## T5 — R4: conservar el ticket durante la ejecución

- **Descripción.** El repositorio en memoria conserva los tickets mientras el proceso está activo, y las consultas de T3 y T4 los encuentran. La persistencia tras reinicio queda fuera de esta tarea (C5).
- **Criterios R<n>.** R4.
- **Dependencias.** T2, T3.
- **Estimación.** 1,5 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r4_ticket_creado_se_puede_consultar_despues`: un ticket creado en una request puede obtenerse en una request posterior.
  - `test_r4_ticket_creado_aparece_en_listado`: el ticket creado aparece en la siguiente consulta del listado.

- [x] T5 — R4: conservar el ticket durante la ejecución. **Nota:** los tests son de caracterización. Pasan sin código nuevo, porque el repositorio en memoria de T2 ya conserva los tickets durante el proceso. Por eso no hubo RED demostrable para esta tarea. Decisión aprobada por el responsable.

## T6 — R5: obtención y listado como consultas separadas

- **Descripción.** Obtener un ticket y listar tickets son endpoints distintos, cada uno con sus tests. Ninguno depende del otro.
- **Criterios R<n>.** R5.
- **Dependencias.** T3, T4.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r5_obtener_ticket_es_consulta_separada_de_listar`: `GET /tickets/{id}` y `GET /tickets` responden por rutas distintas y cada una funciona sin la otra.
  - `test_r5_listar_no_reemplaza_obtener`: un ID válido sigue resolviendo a un único ticket cuando hay varios en el listado.

- [x] T6 — R5: obtención y listado como consultas separadas. **Nota:** tests de caracterización. Pasan sin código nuevo, porque las rutas de obtener y listar son independientes desde T3 y T4. Por eso no hubo RED demostrable. Decisión aprobada por el responsable.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Armar la tabla criterio, test, implementación y estado. Medir cobertura y dejar preparado el texto del PR. No se hace merge ni push.
- **Criterios R<n>.** R1 a R5.
- **Dependencias.** T1 a T6.
- **Estimación.** 1,5 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [x] T7 — Trazabilidad, cobertura y PR. Ver [pr.md](pr.md).
