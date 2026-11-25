# Mesa de Ayuda

Fuente del encargo. La constitución y el backlog se leen después de este archivo.

## Stakeholders

- Martín: soporte y producto.
- Sofía: operaciones.
- Lucía: ingeniería y mantenimiento.

Piden una API de tickets de soporte con SLA por prioridad y escalamiento en tres niveles.

Condiciones del encargo:

- Solamente datos sintéticos.
- Ningún secreto dentro del repositorio.
- Configuración mediante variables de entorno.
- Todo cambio entra por Merge Request con revisión humana.
- Cada criterio `R<n>` tiene al menos un test.
- Stack: Python 3.12, FastAPI, PostgreSQL, SQLite para tests, pytest y Docker Compose.

## Historias de Jira

Orden de implementación. El tablero está en [specs/backlog.md](specs/backlog.md).

### MDA-1 Crear y consultar tickets

Crear tickets de soporte y consultarlos.

### MDA-2 Asignar y responder

Asignar un ticket y responderlo.

### MDA-3 Cerrar tickets

Cerrar un ticket.

### MDA-4 SLA por prioridad

Definir vencimientos según la prioridad.

### MDA-5 Escalar de nivel (1, 2 y 3)

Escalar un ticket entre los niveles 1, 2 y 3.

### MDA-6 SLA vencido: marcar y escalar

Marcar un ticket con el SLA vencido y escalarlo.

### MDA-7 Reportes para operaciones

Reportes para operaciones.
