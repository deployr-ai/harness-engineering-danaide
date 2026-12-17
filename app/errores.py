from fastapi import Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

OBLIGATORIOS = {
    "usuario": "usuario_obligatorio",
    "contrasena": "contrasena_obligatoria",
}

TEXTOS = (
    ("titulo", "titulo_obligatorio", "titulo_invalido"),
    ("cliente", "cliente_obligatorio", "cliente_invalido"),
    ("descripcion", "descripcion_obligatoria", "descripcion_invalida"),
)
PRIORIDADES = ("baja", "media", "alta", "urgente")
CATEGORIAS = ("acceso", "hardware", "software", "conectividad")


def codigo_alta(cuerpo: object) -> str | None:
    if not isinstance(cuerpo, dict):
        return "campo_no_permitido"
    for campo, obligatorio, invalido in TEXTOS:
        if campo not in cuerpo:
            return obligatorio
        valor = cuerpo[campo]
        if not isinstance(valor, str):
            return invalido
        if valor.strip() == "":
            return obligatorio
    if "prioridad" not in cuerpo:
        return "prioridad_obligatoria"
    if cuerpo["prioridad"] not in PRIORIDADES:
        return "prioridad_invalida"
    if "categoria" not in cuerpo:
        return "categoria_obligatoria"
    if cuerpo["categoria"] not in CATEGORIAS:
        return "categoria_invalida"
    if set(cuerpo) - {"titulo", "cliente", "descripcion", "prioridad", "categoria"}:
        return "campo_no_permitido"
    return None


def error(status_code: int, codigo: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": codigo})


async def validacion(request: Request, exc: RequestValidationError) -> JSONResponse:
    faltantes = {e["loc"][-1] for e in exc.errors() if e["type"] == "missing"}
    for campo, codigo in OBLIGATORIOS.items():
        if campo in faltantes:
            return error(422, codigo)
    return await request_validation_exception_handler(request, exc)
