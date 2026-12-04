"""Ticket routes and their shared authorization policy."""

from json import JSONDecodeError
import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from sqlalchemy import create_engine, select
from starlette.concurrency import run_in_threadpool

from app.auth import AuthenticatedIdentity, find_active_session_identity
from app.catalogs import CATEGORY_NAMES, TICKET_PRIORITIES
from app.database import get_database_url
from app.models import Category, Client


_AUTHENTICATION_REQUIRED = "authentication_required"
_FORBIDDEN = "forbidden"
_BEARER_CHALLENGE = "Bearer"
_MAX_CLIENT_ID = 2**63 - 1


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
    category: str = Field(min_length=1, json_schema_extra={"enum": list(CATEGORY_NAMES)})
    priority: str = Field(min_length=1, json_schema_extra={"enum": list(TICKET_PRIORITIES)})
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


async def read_ticket_creation(request: Request, identity: TicketIdentity) -> TicketCreationRequest:
    """Read and validate the body after the ticket access check has succeeded."""
    try:
        payload = await request.json()
    except (JSONDecodeError, UnicodeDecodeError):
        raise RequestValidationError(
            [{"type": "json_invalid", "loc": ("body",), "msg": "Body must be valid JSON"}]
        ) from None

    return await run_in_threadpool(_validate_ticket_creation, payload, identity)


def _validate_ticket_creation(
    body: object, identity: AuthenticatedIdentity
) -> TicketCreationRequest:
    try:
        payload = TicketCreationRequest.model_validate(body)
    except ValidationError as error:
        basic_errors = error.errors(include_input=False, include_context=False, include_url=False)
    else:
        reference_errors = _ticket_reference_errors(
            identity,
            client_id=payload.client_id,
            category=payload.category,
            priority=payload.priority,
        )
        if reference_errors:
            raise RequestValidationError(reference_errors)
        return payload

    errors = [{**item, "loc": ("body", *item["loc"])} for item in basic_errors]
    if isinstance(body, dict) and all(item["loc"] for item in basic_errors):
        invalid_fields = {item["loc"][0] for item in basic_errors}
        # The strict schema leaves fields that passed validation unchanged.
        valid_references = {
            field: body[field]
            for field in ("client_id", "category", "priority")
            if field in body and field not in invalid_fields
        }
        errors.extend(_ticket_reference_errors(identity, **valid_references))
    raise RequestValidationError(errors)


def _ticket_reference_errors(
    identity: AuthenticatedIdentity,
    *,
    client_id: int | None = None,
    category: str | None = None,
    priority: str | None = None,
) -> list[dict[str, object]]:
    category_in_catalog = category in CATEGORY_NAMES
    # Only support can check arbitrary client IDs. The client flow checks ownership first.
    support_client_id = client_id if identity.role == "support" else None
    check_client = support_client_id is not None and support_client_id <= _MAX_CLIENT_ID
    category_exists = False
    client_exists = False

    if category_in_catalog or check_client:
        engine = create_engine(get_database_url(), hide_parameters=True)
        try:
            with engine.connect() as connection:
                if check_client:
                    client_exists = connection.scalar(
                        select(Client.id).where(Client.id == support_client_id)
                    ) is not None
                if category_in_catalog:
                    category_exists = connection.scalar(
                        select(Category.name).where(Category.name == category)
                    ) == category
        finally:
            engine.dispose()

    invalid_fields: dict[str, str] = {}
    if support_client_id is not None and not client_exists:
        invalid_fields["client_id"] = "Client does not exist"
    if category is not None and not category_exists:
        invalid_fields["category"] = "Category is not available in the initial catalog"
    if priority is not None and priority not in TICKET_PRIORITIES:
        invalid_fields["priority"] = "Priority is not in the ticket catalog"
    return [
        {"type": "value_error", "loc": ("body", field), "msg": message}
        for field, message in invalid_fields.items()
    ]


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
