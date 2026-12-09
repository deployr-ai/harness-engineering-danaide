"""Ticket routes and their shared authorization policy."""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth import AuthenticatedIdentity, find_active_session_identity


_AUTHENTICATION_REQUIRED = "authentication_required"
_FORBIDDEN = "forbidden"
_BEARER_CHALLENGE = "Bearer"


def _access_error_content(code: str) -> dict[str, object]:
    return {
        "application/json": {
            "schema": {
                "type": "object",
                "required": ["detail"],
                "properties": {
                    "detail": {
                        "type": "object",
                        "required": ["code"],
                        "properties": {"code": {"type": "string", "const": code}},
                    },
                },
            },
        },
    }


router = APIRouter(
    prefix="/tickets",
    tags=["tickets"],
    responses={
        401: {
            "description": "An active Bearer session is required.",
            "headers": {
                "WWW-Authenticate": {"schema": {"type": "string", "const": _BEARER_CHALLENGE}},
            },
            "content": _access_error_content(_AUTHENTICATION_REQUIRED),
        },
        403: {
            "description": "The authenticated role cannot access tickets.",
            "content": _access_error_content(_FORBIDDEN),
        },
    },
)
ticket_bearer = HTTPBearer(scheme_name="TicketBearer", auto_error=False)


def require_ticket_access(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(ticket_bearer)],
) -> AuthenticatedIdentity:
    identity = None
    if credentials is not None:
        token = credentials.credentials.lstrip(" ")
        if re.fullmatch(r"[A-Za-z0-9_-]+", token):
            identity = find_active_session_identity(token)

    if identity is None:
        raise HTTPException(
            status_code=401,
            detail={"code": _AUTHENTICATION_REQUIRED},
            headers={"WWW-Authenticate": _BEARER_CHALLENGE},
        )
    if identity.role not in {"client", "support"}:
        raise HTTPException(status_code=403, detail={"code": _FORBIDDEN})
    return identity


TicketIdentity = Annotated[AuthenticatedIdentity, Depends(require_ticket_access)]


@router.post("", status_code=501)
def create_ticket(_identity: TicketIdentity) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})


@router.get("", status_code=501)
def list_tickets(_identity: TicketIdentity) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})


@router.get("/{id}", status_code=501)
def get_ticket(id: str, _identity: TicketIdentity) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})
