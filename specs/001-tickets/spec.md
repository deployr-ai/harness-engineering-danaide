# MDA-1 — Crear y consultar tickets

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

Mesa de Ayuda necesita registrar pedidos de soporte y consultarlos. Hoy el encargo no describe un comportamiento previo: esta es la primera fase del backlog y no depende de otra.

Soporte necesita crear un ticket, obtener uno y listar los tickets.

El objetivo de esta historia es crear tickets de soporte y consultarlos. Consultar, en esta fase, es obtener un ticket y listar tickets.

La misión del producto incluye SLA por prioridad y escalamiento en tres niveles. Esas capacidades están en historias posteriores. La prioridad y el vencimiento corresponden a MDA-4. La autenticación, los roles y los permisos quedan fuera de esta historia.

La audiencia de esta fase es soporte y producto. Operaciones entra en los reportes. Ingeniería mantiene el sistema.

## 2. Historias de usuario

Como soporte,
quiero crear un ticket de soporte,
para dejar registrado un pedido.

Como soporte,
quiero obtener un ticket de soporte,
para ver ese pedido.

Como soporte,
quiero listar los tickets de soporte,
para ver los pedidos registrados.

Origen: [MDA-1 Crear y consultar tickets](../../README.md#mda-1-crear-y-consultar-tickets). El actor es soporte, según Martín, soporte y producto.

## 3. Criterios de aceptación

- R1. Cuando se solicita crear un ticket de soporte, el sistema deberá crear ese ticket.
- R2. Cuando se solicita obtener un ticket de soporte, el sistema deberá devolver ese ticket.
- R3. Cuando se solicita listar los tickets de soporte, el sistema deberá devolver el listado de tickets de soporte.
- R4. Mientras un ticket de soporte esté creado, el sistema deberá conservarlo de modo que una consulta que lo alcance pueda devolverlo.
- R5. El sistema deberá atender la obtención de un ticket y el listado de tickets como dos consultas distintas.

R1 corresponde a la historia de crear. R2 y R3 corresponden a consultar: obtener uno y listar. R4 corresponde a conservar lo creado para que esa consulta pueda devolverlo. R5 corresponde a la decisión de que consultar incluye las dos operaciones, por separado.

## 4. Fuera de alcance

- Asignar tickets. Historia MDA-2.
- Responder tickets. Historia MDA-2.
- Cerrar tickets. Historia MDA-3.
- Prioridad y vencimientos. Historia MDA-4.
- Escalar tickets. Historia MDA-5.
- Marcar SLA vencidos. Historia MDA-6.
- Generar reportes operativos. Historia MDA-7.
- Autenticación, autorización, roles y permisos. Quedan fuera de MDA-1.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Preguntas abiertas

El encargo no formula estas preguntas. Cada grupo se lleva una.

- Martín, soporte y producto: ¿La creación devuelve el ticket creado, o solo deja constancia y la consulta es otra operación?
- Sofía, operaciones: ¿Operaciones usa el listado de MDA-1, o su primera vista del trabajo son los reportes de MDA-7?
- Lucía, ingeniería y mantenimiento: ¿Conservar un ticket creado obliga a que siga disponible después de un reinicio, o alcanza con conservarlo durante esa ejecución? El encargo no define retención.

Siguen abiertas, además:

1. ¿Qué datos son obligatorios para crear un ticket, y qué datos devuelven la obtención de un ticket y el listado?
2. ¿Cómo se identifica el ticket que se obtiene?
3. ¿Cómo responde el sistema si faltan datos para crear, si el ticket pedido no existe, o si el listado no tiene tickets?
4. ¿El listado tiene filtros, orden o paginación?

## 6. Trazabilidad

- Historia: [MDA-1 Crear y consultar tickets](../../README.md#mda-1-crear-y-consultar-tickets).
- Identificador: MDA-1. El README no contiene una URL de Jira.
- Fase: [MDA-1 — Crear y consultar tickets](../backlog.md). La casilla sigue en `[ ]`.
- Stakeholder: Martín, soporte y producto, según [README.md](../../README.md).
- Crear un ticket: historia de usuario de alta, criterio R1.
- Obtener un ticket: historia de usuario de obtención, criterio R2.
- Listar tickets: historia de usuario de listado, criterio R3.
- Un ticket creado sigue disponible para una consulta que lo alcance: criterio R4.
- Obtener un ticket y listarlos son dos consultas distintas: criterio R5.
- Tests: no hay. Cada `R<n>` todavía no tiene un test. La fase no está cubierta.
