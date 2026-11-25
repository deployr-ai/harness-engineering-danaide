"""Rutas HTTP de tickets."""

from fastapi import APIRouter, Request, status

from mesa_de_ayuda.schemas import Ticket, TicketCreate
from mesa_de_ayuda.service import TicketService

router = APIRouter()


def get_service(request: Request) -> TicketService:
    return request.app.state.ticket_service


@router.post("/tickets", status_code=status.HTTP_201_CREATED, response_model=Ticket)
def crear_ticket(data: TicketCreate, request: Request) -> Ticket:
    return get_service(request).create(data)
