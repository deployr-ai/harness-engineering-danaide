from fastapi import Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

OBLIGATORIOS = {
    "usuario": "usuario_obligatorio",
    "contrasena": "contrasena_obligatoria",
}


def error(status_code: int, codigo: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": codigo})


async def validacion(request: Request, exc: RequestValidationError) -> JSONResponse:
    faltantes = {e["loc"][-1] for e in exc.errors() if e["type"] == "missing"}
    for campo, codigo in OBLIGATORIOS.items():
        if campo in faltantes:
            return error(422, codigo)
    return await request_validation_exception_handler(request, exc)
