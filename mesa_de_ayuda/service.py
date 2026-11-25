"""Reglas de negocio de tickets."""

from uuid import UUID, uuid4

from mesa_de_ayuda.repository import InMemoryTicketRepository
from mesa_de_ayuda.schemas import Ticket, TicketCreate


class TicketService:
    def __init__(self, repository: InMemoryTicketRepository) -> None:
        self._repository = repository

    def create(self, data: TicketCreate) -> Ticket:
        ticket = Ticket(id=uuid4(), titulo=data.titulo, descripcion=data.descripcion)
        return self._repository.add(ticket)

    def list(self) -> list[Ticket]:
        return self._repository.list()

    def get(self, raw_id: str) -> Ticket | None:
        # Un ID con formato inválido no existe: se responde igual que un ID inexistente (D4).
        try:
            ticket_id = UUID(raw_id)
        except ValueError:
            return None
        return self._repository.get(ticket_id)
