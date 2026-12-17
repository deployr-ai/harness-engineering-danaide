import time

import jwt
from sqlalchemy import text

import app.config
import app.db
import app.main
from app.semilla import cargar

OCHO_HORAS = 8 * 60 * 60


def test_r12_credenciales_validas_entregan_token(cliente):
    for usuario, contrasena in (
        ("agente", "agente-sintetico"),
        ("operaciones", "operaciones-sintetico"),
    ):
        respuesta = cliente.post(
            "/sesion",
            json={"usuario": usuario, "contrasena": contrasena},
        )
        assert respuesta.status_code == 200
        cuerpo = respuesta.json()
        assert set(cuerpo) == {"token", "tipo"}
        assert isinstance(cuerpo["token"], str) and cuerpo["token"]
        assert cuerpo["tipo"] == "bearer"


def test_r18_el_token_dura_ocho_horas(cliente):
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200
    datos = jwt.decode(
        respuesta.json()["token"],
        app.config.TOKEN_SECRETO,
        algorithms=["HS256"],
    )
    assert datos["sub"] == "agente"
    assert datos["rol"] == "agente"
    assert datos["exp"] - datos["iat"] == OCHO_HORAS
    assert abs(datos["iat"] - time.time()) < 60


def test_r12_la_contrasena_no_se_guarda_en_claro(cliente):
    with app.db.engine.connect() as conexion:
        hash_guardado = conexion.execute(
            text("SELECT hash_contrasena FROM usuarios WHERE usuario = 'agente'")
        ).scalar_one()
    assert hash_guardado != "agente-sintetico"
    assert "agente-sintetico" not in hash_guardado


def test_r12_la_carga_se_puede_repetir(cliente):
    cargar()
    cargar()
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200


def test_r13_credenciales_invalidas_no_entregan_token(cliente):
    for usuario, contrasena in (
        ("agente", "otra"),
        ("desconocido", "agente-sintetico"),
        ("Agente", "agente-sintetico"),
        ("agente", ""),
        ("agente", "agente-sintetico "),
    ):
        respuesta = cliente.post(
            "/sesion",
            json={"usuario": usuario, "contrasena": contrasena},
        )
        assert respuesta.status_code == 401, (usuario, contrasena)
        assert respuesta.json() == {"detail": "credenciales_invalidas"}


def test_r30_sesion_sin_usuario_o_contrasena_se_rechaza(cliente):
    for cuerpo, codigo in (
        ({"contrasena": "agente-sintetico"}, "usuario_obligatorio"),
        ({"usuario": "agente"}, "contrasena_obligatoria"),
        ({}, "usuario_obligatorio"),
    ):
        respuesta = cliente.post("/sesion", json=cuerpo)
        assert respuesta.status_code == 422, cuerpo
        assert respuesta.json() == {"detail": codigo}


def test_r19_carga_agente_y_operaciones_con_comparacion_exacta(cliente):
    for usuario, contrasena in (
        ("agente", "agente-sintetico"),
        ("operaciones", "operaciones-sintetico"),
    ):
        respuesta = cliente.post(
            "/sesion",
            json={"usuario": usuario, "contrasena": contrasena},
        )
        assert respuesta.status_code == 200, usuario
        datos = jwt.decode(
            respuesta.json()["token"],
            app.config.TOKEN_SECRETO,
            algorithms=["HS256"],
        )
        assert datos["sub"] == usuario
        assert datos["rol"] == usuario
        for variante in (
            {"usuario": usuario.upper(), "contrasena": contrasena},
            {"usuario": f" {usuario}", "contrasena": contrasena},
            {"usuario": f"{usuario} ", "contrasena": contrasena},
            {"usuario": usuario, "contrasena": contrasena.upper()},
            {"usuario": usuario, "contrasena": f" {contrasena}"},
            {"usuario": usuario, "contrasena": f"{contrasena} "},
        ):
            rechazo = cliente.post("/sesion", json=variante)
            assert rechazo.status_code == 401, variante
            assert rechazo.json() == {"detail": "credenciales_invalidas"}, variante
