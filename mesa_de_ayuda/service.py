"""Reglas de negocio de tickets."""

from uuid import uuid4

from mesa_de_ayuda.repository import InMemoryTicketRepository
from mesa_de_ayuda.schemas import Ticket, TicketCreate


class TicketService:
    def __init__(self, repository: InMemoryTicketRepository) -> None:
        self._repository = repository

    def create(self, data: TicketCreate) -> Ticket:
        ticket = Ticket(id=uuid4(), titulo=data.titulo, descripcion=data.descripcion)
        return self._repository.add(ticket)
