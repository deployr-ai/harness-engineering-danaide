"""T1 — Base técnica: estructura, configuración por entorno y pytest.

Tests de base. No corresponden a ningún criterio R<n> de MDA-1.
"""

from fastapi import FastAPI

from mesa_de_ayuda.app import create_app
from mesa_de_ayuda.config import load_settings


def test_app_es_una_aplicacion_fastapi():
    app = create_app()

    assert isinstance(app, FastAPI)


def test_config_lee_variables_de_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_ENV", "test")

    settings = load_settings()

    assert settings.env == "test"
