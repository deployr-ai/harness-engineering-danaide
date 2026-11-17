# Constitución — Mesa de Ayuda

Gobierno del proyecto. Un spec que contradiga esta constitución se corrige antes de implementar. El comportamiento de cada historia se escribe en su spec, no aquí.

El encargo está en [README.md](README.md). El orden de implementación está en [specs/backlog.md](specs/backlog.md).

## 1. Misión y audiencia

Mesa de Ayuda ofrece una API de tickets de soporte con SLA por prioridad y escalamiento en tres niveles.

El problema que resuelve es el que enuncian los stakeholders: hace falta esa API para crear y operar tickets de soporte, con vencimientos según la prioridad y escalamiento en los niveles 1, 2 y 3.

Audiencia:

- Martín, soporte y producto.
- Sofía, operaciones.
- Lucía, ingeniería y mantenimiento.

Objetivos del producto, en el alcance de las historias MDA-1 a MDA-7:

- Crear tickets de soporte y consultarlos.
- Asignar un ticket y responderlo.
- Cerrar un ticket.
- Definir vencimientos según la prioridad.
- Escalar un ticket entre los niveles 1, 2 y 3.
- Marcar un ticket con el SLA vencido y escalarlo.
- Ofrecer reportes para operaciones.

## 2. Stack y arquitectura

Tecnologías confirmadas por el encargo:

- Python 3.12
- FastAPI
- PostgreSQL
- SQLite para tests
- pytest
- Docker Compose

La arquitectura es la de una API. Los módulos separan responsabilidades. El stack vive en esta constitución. Los specs no eligen librerías, persistencia ni códigos propios de un framework.

Principios de diseño justificados por el encargo:

- Modularidad: cada módulo tiene una responsabilidad reconocible.
- Configuración por variables de entorno. Las reglas de negocio no se hardcodean.
- Validación de entradas. Las reglas concretas de cada operación viven en el spec de su historia.
- Cada criterio `R<n>` tiene al menos un test.
- Todo cambio entra por Merge Request con revisión humana.

Esta constitución no incorpora agentes, modelos de lenguaje, memoria de conversación ni human-in-the-loop de un agente. Ninguna historia del encargo los pide.

El encargo no pide integraciones externas. Esta constitución no diseña ninguna.

## 3. Calidad

Cada historia tiene un spec con estas secciones: contexto, historias de usuario, criterios de aceptación en EARS, fuera de alcance, preguntas abiertas y trazabilidad a Jira.

Los criterios de aceptación se escriben en EARS y llevan id `R1`, `R2`, `R3` y los siguientes que hagan falta. Cada criterio es atómico y verificable.

Cada `R<n>` tiene al menos un test.

Escribir el spec no cierra la fase. La casilla del backlog se marca cuando el comportamiento de la historia y sus tests están hechos y el cambio entra por Merge Request con revisión humana.

Una historia no se marca hecha si falta un requisito de su spec o un test obligatorio.

El encargo no confirma linter, formateador ni chequeo de tipos. Esta constitución no los nombra.

El manejo de errores de negocio no se cataloga aquí. Cada spec lo define cuando el encargo no lo hizo. Un fallo no se documenta como éxito.

## 4. Seguridad y datos

Confirmado por el encargo:

- Solamente datos sintéticos.
- Ningún secreto en el repositorio. `.env` no se versiona.
- La configuración entra por variables de entorno.
- Las entradas se validan. El spec de cada historia fija qué es válido en esa operación.

Los stakeholders no definieron autenticación, autorización, roles, permisos, auditoría de operaciones ni retención. Esta constitución no inventa ese modelo. El spec de la historia que lo necesite lo pregunta antes de fijarlo.

## 5. Forma de trabajo

1. Leer [README.md](README.md), esta constitución y [specs/backlog.md](specs/backlog.md).
2. Preguntar lo que no esté claro, agrupado por archivo, y esperar la respuesta.
3. Preparar el borrador, presentarlo y escribir los archivos solo después de la aprobación explícita.
4. Trabajar una fase del backlog por vez, en orden, empezando por la primera casilla sin marcar.
5. Escribir el spec de esa historia y enlazarla. El spec no contiene decisiones de stack.
6. Mantener la trazabilidad historia de Jira, spec, criterios `R<n>` y tests.
7. Con el spec acordado, seguir test, implementación y validación. Escribir el spec no marca la casilla. La casilla se marca cuando el comportamiento y sus tests están hechos.
8. No se abre la fase siguiente con la anterior sin cerrar.
9. El cambio entra por Merge Request con revisión humana. No hay commit, merge ni push sin autorización explícita.
