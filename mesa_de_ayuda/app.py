"""Fábrica de la aplicación FastAPI."""

from fastapi import FastAPI

from mesa_de_ayuda.repository import InMemoryTicketRepository
from mesa_de_ayuda.routes import router
from mesa_de_ayuda.service import TicketService


def create_app() -> FastAPI:
    app = FastAPI(title="Mesa de Ayuda")
    app.state.ticket_service = TicketService(InMemoryTicketRepository())
    app.include_router(router)
    return app
