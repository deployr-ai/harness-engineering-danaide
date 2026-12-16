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


def test_r15_operaciones_no_crea_ni_consulta_ni_lista(cliente):
    sesion = cliente.post(
        "/sesion",
        json={"usuario": "operaciones", "contrasena": "operaciones-sintetico"},
    )
    assert sesion.status_code == 200
    headers = {"Authorization": f"Bearer {sesion.json()['token']}"}
    crear = cliente.post("/tickets", json=CUERPO, headers=headers)
    consulta = cliente.get("/tickets/999999", headers=headers)
    listado = cliente.get("/tickets", headers=headers)
    for respuesta in (crear, consulta, listado):
        assert respuesta.status_code == 403
        assert respuesta.json() == {"detail": "rol_no_autorizado"}
    assert consulta.status_code != 404


def test_r31_un_rol_que_no_es_agente_se_rechaza(cliente):
    ahora = int(time.time())
    otro = jwt.encode(
        {"sub": "alguien", "rol": "otro", "iat": ahora, "exp": ahora + 3600},
        TOKEN_SECRETO,
        algorithm="HS256",
    )
    sin_rol = jwt.encode(
        {"sub": "alguien", "iat": ahora, "exp": ahora + 3600},
        TOKEN_SECRETO,
        algorithm="HS256",
    )
    for token in (otro, sin_rol):
        respuesta = cliente.post(
            "/tickets",
            json=CUERPO,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert respuesta.status_code == 403
        assert respuesta.json() == {"detail": "rol_no_autorizado"}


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
