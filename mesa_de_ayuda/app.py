"""Fábrica de la aplicación FastAPI."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    return FastAPI(title="Mesa de Ayuda")
