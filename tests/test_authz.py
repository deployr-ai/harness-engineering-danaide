import time

import jwt

from app.config import TOKEN_SECRETO

CUERPO = {
    "titulo": "Corte de red",
    "cliente": "Cliente Sintetico",
    "descripcion": "Sin enlace",
    "prioridad": "alta",
    "categoria": "software",
}

OTRO_SECRETO = "otro-secreto-sintetico"


def operaciones(cliente, headers):
    return (
        cliente.post("/tickets", json=CUERPO, headers=headers),
        cliente.get("/tickets/999999", headers=headers),
        cliente.get("/tickets", params={"prioridad": "no-existe"}, headers=headers),
    )


def assert_token_invalido(respuestas):
    for respuesta in respuestas:
        assert respuesta.status_code == 401
        assert respuesta.json() == {"detail": "token_invalido"}


def test_r14_sin_token_valido_rechaza_las_tres_operaciones(cliente):
    ahora = int(time.time())
    firma_ajena = jwt.encode(
        {"sub": "agente", "rol": "agente", "iat": ahora, "exp": ahora + 3600},
        OTRO_SECRETO,
        algorithm="HS256",
    )
    variantes = (
        {},
        {"Authorization": "Basic abc"},
        {"Authorization": "Bearer "},
        {"Authorization": f"Bearer {firma_ajena}"},
    )
    for headers in variantes:
        crear, consulta, listado = operaciones(cliente, headers)
        assert_token_invalido((crear, consulta, listado))
        assert consulta.status_code != 404
        assert listado.status_code != 422


def test_r14_rechaza_un_token_vencido(cliente):
    ahora = int(time.time())
    vencido = jwt.encode(
        {"sub": "agente", "rol": "agente", "iat": ahora - 7200, "exp": ahora - 3600},
        TOKEN_SECRETO,
        algorithm="HS256",
    )
    sin_exp = jwt.encode(
        {"sub": "agente", "rol": "agente", "iat": ahora},
        TOKEN_SECRETO,
        algorithm="HS256",
    )
    for token in (vencido, sin_exp):
        assert_token_invalido(
            operaciones(cliente, {"Authorization": f"Bearer {token}"})
        )
