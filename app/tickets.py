"""Ticket routes and their shared authorization policy."""

from json import JSONDecodeError
import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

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


class TicketCreationRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    client_id: int = Field(
        gt=0, description="Positive JSON integer without decimal or exponent notation."
    )
    category: str = Field(min_length=1)
    priority: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=5000)

    @field_validator("category", "priority", "description")
    @classmethod
    def require_nonblank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field must not be blank")
        return value


class TicketFieldError(BaseModel):
    type: str
    loc: list[str | int]
    msg: str


class TicketCreationValidationError(BaseModel):
    detail: list[TicketFieldError]


async def read_ticket_creation(request: Request, _identity: TicketIdentity) -> TicketCreationRequest:
    """Read and validate the body after the ticket access check has succeeded."""
    try:
        payload = await request.json()
    except (JSONDecodeError, UnicodeDecodeError):
        raise RequestValidationError(
            [{"type": "json_invalid", "loc": ("body",), "msg": "Body must be valid JSON"}]
        ) from None

    try:
        return TicketCreationRequest.model_validate(payload)
    except ValidationError as error:
        raise RequestValidationError(
            [
                {**item, "loc": ("body", *item["loc"])}
                for item in error.errors(include_input=False, include_context=False, include_url=False)
            ]
        ) from None


@router.post(
    "",
    status_code=501,
    responses={422: {"model": TicketCreationValidationError, "description": "Invalid ticket body."}},
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": TicketCreationRequest.model_json_schema()}},
        },
    },
)
def create_ticket(
    _identity: TicketIdentity,
    _payload: Annotated[TicketCreationRequest, Depends(read_ticket_creation)],
) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})


@router.get("", status_code=501)
def list_tickets(_identity: TicketIdentity) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})


@router.get("/{id}", status_code=501)
def get_ticket(id: str, _identity: TicketIdentity) -> None:
    raise HTTPException(status_code=501, detail={"code": "tickets_not_implemented"})
