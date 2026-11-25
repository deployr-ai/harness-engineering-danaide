"""Repositorio de tickets en memoria. Vive mientras dure el proceso (D1)."""

from uuid import UUID

from mesa_de_ayuda.schemas import Ticket


class InMemoryTicketRepository:
    def __init__(self) -> None:
        # dict conserva el orden de inserción: es el orden de creación (D7).
        self._tickets: dict[UUID, Ticket] = {}

    def add(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket

    def get(self, ticket_id: UUID) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def list(self) -> list[Ticket]:
        return list(self._tickets.values())
