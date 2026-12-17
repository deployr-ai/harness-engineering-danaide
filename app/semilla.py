from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine
from app.modelos import Usuario

hasher = PasswordHash.recommended()

USUARIOS = (
    ("agente", "agente-sintetico", "agente"),
    ("operaciones", "operaciones-sintetico", "operaciones"),
)


def cargar() -> None:
    with Session(engine) as sesion:
        for usuario, contrasena, rol in USUARIOS:
            existente = sesion.scalar(select(Usuario).where(Usuario.usuario == usuario))
            if existente is None:
                sesion.add(
                    Usuario(
                        usuario=usuario,
                        hash_contrasena=hasher.hash(contrasena),
                        rol=rol,
                    )
                )
        sesion.commit()
