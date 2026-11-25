"""Schemas de entrada y salida de tickets. Contrato provisorio D8 (ver plan.md)."""

from uuid import UUID

from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    titulo: str = Field(min_length=1)
    descripcion: str | None = None


class Ticket(BaseModel):
    id: UUID
    titulo: str
    descripcion: str | None = None
