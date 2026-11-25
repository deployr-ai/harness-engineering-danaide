"""Rutas HTTP de tickets."""

from fastapi import APIRouter, HTTPException, Request, status

from mesa_de_ayuda.schemas import Ticket, TicketCreate
from mesa_de_ayuda.service import TicketService

router = APIRouter()


def get_service(request: Request) -> TicketService:
    return request.app.state.ticket_service


@router.post("/tickets", status_code=status.HTTP_201_CREATED, response_model=Ticket)
def crear_ticket(data: TicketCreate, request: Request) -> Ticket:
    return get_service(request).create(data)


@router.get("/tickets", response_model=list[Ticket])
def listar_tickets(request: Request) -> list[Ticket]:
    return get_service(request).list()


@router.get("/tickets/{ticket_id}", response_model=Ticket)
def obtener_ticket(ticket_id: str, request: Request) -> Ticket:
    ticket = get_service(request).get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket no encontrado")
    return ticket
