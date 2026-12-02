import time
from contextlib import asynccontextmanager

import jwt
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import TOKEN_HORAS, TOKEN_SECRETO
from app.db import engine
from app.modelos import Base, Usuario
from app.semilla import cargar, hasher


@asynccontextmanager
async def lifespan(_aplicacion: FastAPI):
    Base.metadata.create_all(engine)
    cargar()
    yield


app = FastAPI(lifespan=lifespan)


class Credenciales(BaseModel):
    usuario: str
    contrasena: str


@app.post("/sesion")
def iniciar_sesion(cuerpo: Credenciales):
    with Session(engine) as sesion:
        usuario = sesion.scalar(select(Usuario).where(Usuario.usuario == cuerpo.usuario))
        if usuario is None or not hasher.verify(cuerpo.contrasena, usuario.hash_contrasena):
            return
        ahora = int(time.time())
        token = jwt.encode(
            {
                "sub": usuario.usuario,
                "rol": usuario.rol,
                "iat": ahora,
                "exp": ahora + TOKEN_HORAS * 3600,
            },
            TOKEN_SECRETO,
            algorithm="HS256",
        )
    return {"token": token, "tipo": "bearer"}
