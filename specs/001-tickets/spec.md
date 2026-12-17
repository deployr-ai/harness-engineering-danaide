# MDA-1 — Crear y consultar tickets

Historia: [MDA-1](../../README.md#historias-cargadas-en-jira).

Los acuerdos de proyecto están en [constitution.md](../../constitution.md). Este spec no elige stack.

## Contexto

Un agente de soporte registra un ticket y después lo busca. Al crearlo indica título, cliente, descripción, prioridad y categoría. El ticket queda abierto y en nivel 1.

La prioridad es una lista cerrada: `baja`, `media`, `alta`, `urgente`. La categoría es una lista cerrada: `acceso`, `hardware`, `software`, `conectividad`. El cliente es texto libre sintético. Título y descripción son obligatorios.

Crear, consultar por identificador y listar exigen un agente autenticado, con el token Bearer de la constitución. El rol `operaciones` no realiza estas operaciones. Tampoco las realiza un token válido cuyo rol no es `agente`.

Al arrancar se cargan dos usuarios sintéticos. Se comparan usuario y contraseña tal cual, sin recortar:

- `agente` / `agente-sintetico`, rol `agente`.
- `operaciones` / `operaciones-sintetico`, rol `operaciones`.

Un token entregado con credenciales válidas dura ocho horas.

El listado acepta filtros por prioridad, categoría, cliente y título. Prioridad y categoría coinciden de forma exacta. Cliente y título coinciden si el texto aparece en el campo, sin distinguir mayúsculas de minúsculas, distinguiendo acentos y sin colapsar espacios internos. Con varios filtros, el ticket tiene que cumplir todos. El listado sale ordenado por identificador ascendente.

El identificador del ticket es un entero mayor o igual a 1, único, y crece con cada alta. Título, cliente y descripción no tienen longitud máxima.

## Historias

- [MDA-1](../../README.md#historias-cargadas-en-jira) — Crear y consultar tickets.

## Criterios

Cada rechazo responde con un solo código de la tabla de códigos. El cuerpo es exactamente `{"detail": "<codigo>"}`.

R1. Cuando un agente autenticado crea un ticket con título, cliente y descripción con texto, y con una prioridad y una categoría de las listas cerradas, el sistema debe guardar el ticket, asignarle un identificador único, dejarlo abierto y en nivel 1, y devolverlo con esos datos.

R2. Si al crear falta título, cliente, descripción, prioridad o categoría, o el título, el cliente o la descripción están vacíos o contienen solo espacios, entonces el sistema debe rechazar la creación.

R3. Si la prioridad no es `baja`, `media`, `alta` ni `urgente`, entonces el sistema debe rechazar la creación. Un espacio de más no se recorta: `alta ` no es `alta`.

R4. Si la categoría no es `acceso`, `hardware`, `software` ni `conectividad`, entonces el sistema debe rechazar la creación. Un espacio de más no se recorta: `software ` no es `software`.

R5. Cuando un agente autenticado consulta un identificador que existe, el sistema debe devolver ese ticket.

R6. Si se consulta un identificador entero mayor o igual a 1 que no existe, entonces el sistema debe rechazar la consulta.

R7. Cuando un agente autenticado lista sin filtros, el sistema debe devolver todos los tickets.

R8. Cuando un agente autenticado lista con uno o más filtros, el sistema debe devolver solo los tickets que cumplen todos los filtros enviados. Cero coincidencias es un listado vacío.

R9. Cuando el filtro es prioridad o categoría, el sistema debe conservar el ticket solo si el campo es igual al valor indicado.

R10. Cuando el filtro es cliente o título, el sistema debe conservar el ticket si el texto indicado aparece en ese campo, sin distinguir mayúsculas de minúsculas. Los extremos del filtro se recortan antes de buscar.

R11. Si el filtro de prioridad o de categoría no pertenece a su lista cerrada, entonces el sistema debe rechazar el listado.

R12. Cuando se presentan usuario y contraseña válidos de un usuario sintético, el sistema debe entregar un token Bearer.

R13. Si el usuario o la contraseña no corresponden a un usuario sintético cargado, entonces el sistema debe rechazar la entrega del token. Un espacio de más en la contraseña no coincide.

R14. Si la llamada no incluye un token Bearer válido, entonces el sistema debe rechazar crear, consultar por identificador y listar. Un token vencido o sin momento de vencimiento también se rechaza. Sin token, un identificador que no existe se rechaza por el token, antes de buscarlo.

R15. Si el token Bearer válido corresponde al rol `operaciones`, entonces el sistema debe rechazar crear, consultar por identificador y listar. Con ese token, un identificador que no existe se rechaza por el rol, antes de buscarlo.

R16. Cuando un agente autenticado crea un ticket, el sistema debe asignarle un identificador entero mayor o igual a 1. El identificador de un alta posterior es mayor que el anterior.

R17. Cuando un agente autenticado lista tickets, el sistema debe devolverlos ordenados por identificador ascendente.

R18. Cuando se entregan credenciales válidas, el token Bearer dura ocho horas.

R19. Los usuarios sintéticos cargados al arrancar son `agente` con contraseña `agente-sintetico` y `operaciones` con contraseña `operaciones-sintetico`. La comparación es exacta.

R20. Título, cliente y descripción no tienen longitud máxima. Un texto largo se acepta y se devuelve igual al enviado.

R21. Cuando el título, el cliente o la descripción tienen contenido, el sistema debe guardarlos sin espacios ni saltos de línea en los extremos, y debe conservar los espacios internos. Prioridad y categoría no se recortan.

R22. Si el cuerpo trae más de un error, el sistema debe informar un solo rechazo: el primero entre título, cliente, descripción, prioridad y categoría. En la sesión, usuario antes que contraseña. En el listado, prioridad antes que categoría, y cualquiera de esas dos antes que un filtro de texto.

R23. Si el filtro de cliente o de título está presente y, después de recortar los extremos, queda vacío, entonces el sistema debe rechazar el listado. Un listado sin esos parámetros sigue devolviendo los tickets.

R24. Cuando el filtro es cliente o título, el sistema debe distinguir acentos y no debe colapsar los espacios internos del filtro ni del campo.

R25. Si el alta trae un campo distinto de título, cliente, descripción, prioridad y categoría, entonces el sistema debe rechazar la creación. Estado y nivel los fija el sistema en el alta que sí pasa.

R26. Si el identificador de la consulta no es un entero mayor o igual a 1, entonces el sistema debe rechazar la consulta. Eso cubre un texto, un decimal, cero y un negativo, y es distinto de R6.

R27. El sistema debe permitir dos tickets con el mismo título, el mismo cliente y la misma descripción. Cada uno queda con su identificador.

R28. Si el título, el cliente o la descripción no son texto, entonces el sistema debe rechazar la creación.

R29. El ticket devuelto tiene exactamente `id`, `titulo`, `cliente`, `descripcion`, `prioridad`, `categoria`, `estado` y `nivel`. `estado` es `abierto` y `nivel` es el entero `1`. El listado es un arreglo de esos tickets, sin envoltura. La sesión válida devuelve exactamente `token` y `tipo` con valor `bearer`.

R30. Si falta el usuario o la contraseña al pedir el token, entonces el sistema debe rechazar el pedido. Si faltan los dos, se informa la falta de usuario. Eso es distinto de R13.

R31. Si el token Bearer válido tiene un rol distinto de `agente`, o no trae rol, entonces el sistema debe rechazar crear, consultar por identificador y listar.

## Códigos

| Situación | HTTP | `detail` |
| --- | --- | --- |
| Alta correcta | 201 | el ticket |
| Consulta correcta | 200 | el ticket |
| Listado correcto, también vacío o sin coincidencias | 200 | arreglo |
| Título ausente, vacío o solo espacios | 422 | `titulo_obligatorio` |
| Título con un tipo distinto de texto | 422 | `titulo_invalido` |
| Cliente ausente, vacío o solo espacios | 422 | `cliente_obligatorio` |
| Cliente con un tipo distinto de texto | 422 | `cliente_invalido` |
| Descripción ausente, vacía o solo espacios | 422 | `descripcion_obligatoria` |
| Descripción con un tipo distinto de texto | 422 | `descripcion_invalida` |
| Prioridad ausente | 422 | `prioridad_obligatoria` |
| Prioridad distinta de `baja`, `media`, `alta`, `urgente` | 422 | `prioridad_invalida` |
| Categoría ausente | 422 | `categoria_obligatoria` |
| Categoría distinta de `acceso`, `hardware`, `software`, `conectividad` | 422 | `categoria_invalida` |
| Filtro de prioridad o de categoría fuera de su lista | 422 | `prioridad_invalida` o `categoria_invalida` |
| Filtro de cliente o de título presente y vacío o en blanco | 422 | `filtro_vacio` |
| Campo de más en el alta | 422 | `campo_no_permitido` |
| Identificador que no es un entero mayor o igual a 1 | 422 | `identificador_invalido` |
| Entero mayor o igual a 1 que no existe | 404 | `identificador_inexistente` |
| Falta `usuario` en la sesión | 422 | `usuario_obligatorio` |
| Falta `contrasena` en la sesión | 422 | `contrasena_obligatoria` |
| Usuario o contraseña que no coinciden con la carga | 401 | `credenciales_invalidas` |
| Sin token, esquema distinto, token vacío, firma inválida, vencido o sin vencimiento | 401 | `token_invalido` |
| Token vigente cuyo rol no es `agente` | 403 | `rol_no_autorizado` |

## Fuera de alcance

- Asignar y responder tickets ([MDA-2](../../README.md#historias-cargadas-en-jira)).
- Cerrar tickets ([MDA-3](../../README.md#historias-cargadas-en-jira)).
- Plazos de SLA por prioridad ([MDA-4](../../README.md#historias-cargadas-en-jira)).
- Cambiar el nivel del ticket ([MDA-5](../../README.md#historias-cargadas-en-jira)). El alta lo deja en nivel 1.
- Marcar un SLA vencido y escalar por ese motivo ([MDA-6](../../README.md#historias-cargadas-en-jira)).
- Reportes de operaciones ([MDA-7](../../README.md#historias-cargadas-en-jira)).
- Alta, baja y cambio de rol de usuarios. Los usuarios sintéticos se cargan al arrancar.
- Paginación del listado. La respuesta incluye cada ticket que cumple.
- Decisiones de stack. Están en la constitución.
