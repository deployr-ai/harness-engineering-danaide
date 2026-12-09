from collections.abc import Iterator

import pytest
from auth_helpers import login_as, ticket_rows
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy.engine import Engine

from app.main import app
from app.models import Category
from app.tickets import TicketCreationRequest


@pytest.fixture
def ticket_client(auth_context: tuple[TestClient, Engine]) -> Iterator[TestClient]:
    client, engine = auth_context
    before = ticket_rows(engine)
    yield client
    assert ticket_rows(engine) == before


@pytest.fixture
def client_headers(ticket_client: TestClient) -> dict[str, str]:
    token = login_as(ticket_client, "cliente-10001", "MDA_SEED_PASSWORD_CLIENT_10001")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def support_headers(ticket_client: TestClient) -> dict[str, str]:
    token = login_as(ticket_client, "soporte-demo", "MDA_SEED_PASSWORD_SUPPORT")
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("field", ["client_id", "category", "priority", "description"])
def test_r8_ticket_creation_requires_each_field(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    field: str,
) -> None:
    del valid_ticket_payload[field]

    response = ticket_client.post("/tickets", headers=client_headers, json=valid_ticket_payload)

    assert _validation_locations(response) == {("body", field)}


@pytest.mark.parametrize("field", ["category", "priority", "description"])
@pytest.mark.parametrize("value", ["", " \t\n\u00a0"], ids=["empty", "whitespace"])
def test_r8_ticket_creation_requires_nonblank_text(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    field: str,
    value: str,
) -> None:
    valid_ticket_payload[field] = value

    response = ticket_client.post("/tickets", headers=client_headers, json=valid_ticket_payload)

    assert _validation_locations(response) == {("body", field)}


def test_r8_ticket_creation_reports_all_invalid_fields(
    ticket_client: TestClient, client_headers: dict[str, str]
) -> None:
    response = ticket_client.post("/tickets", headers=client_headers, json={"description": " "})

    assert _validation_locations(response) == {
        ("body", "client_id"),
        ("body", "category"),
        ("body", "priority"),
        ("body", "description"),
    }


@pytest.mark.parametrize(
    "description",
    [pytest.param("á", id="one-character"), pytest.param(" " + "á" * 4998 + " ", id="5000")],
)
def test_r8_ticket_creation_accepts_descriptions_within_limit(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    description: str,
) -> None:
    valid_ticket_payload["description"] = description

    response = ticket_client.post("/tickets", headers=client_headers, json=valid_ticket_payload)

    assert response.status_code == 501
    assert response.json() == {"detail": {"code": "tickets_not_implemented"}}


def test_r8_ticket_creation_counts_spaces_in_unicode_description(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    marker = "synthetic-description-marker"
    valid_ticket_payload["description"] = " " + marker + "á" * (4999 - len(marker)) + " "

    response = ticket_client.post("/tickets", headers=client_headers, json=valid_ticket_payload)

    assert _validation_locations(response) == {("body", "description")}
    assert marker not in response.text


def test_r8_ticket_creation_preserves_the_original_description(
    valid_ticket_payload: dict[str, int | str],
) -> None:
    original_description = "  áñ\t "
    valid_ticket_payload["description"] = original_description

    assert TicketCreationRequest.model_validate(valid_ticket_payload).description == original_description


@pytest.mark.parametrize("field", ["client_id", "category", "priority", "description"])
def test_r31_ticket_creation_rejects_null_fields(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    field: str,
) -> None:
    response = ticket_client.post(
        "/tickets", headers=client_headers, json={**valid_ticket_payload, field: None}
    )

    assert _validation_locations(response) == {("body", field)}


@pytest.mark.parametrize(
    "client_id",
    [
        pytest.param(0, id="zero"),
        pytest.param(-1, id="negative"),
        pytest.param(1.5, id="fractional-number"),
        pytest.param(1.0, id="integral-decimal"),
        pytest.param("10001", id="numeric-string"),
        pytest.param(True, id="boolean"),
        pytest.param({"value": 10001}, id="object"),
        pytest.param([10001], id="list"),
    ],
)
def test_r31_ticket_creation_requires_a_positive_json_integer_client_id(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    client_id: object,
) -> None:
    response = ticket_client.post(
        "/tickets", headers=client_headers, json={**valid_ticket_payload, "client_id": client_id}
    )

    assert _validation_locations(response) == {("body", "client_id")}


@pytest.mark.parametrize("field", ["category", "priority", "description"])
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(1, id="integer"),
        pytest.param(1.5, id="decimal"),
        pytest.param(False, id="boolean"),
        pytest.param({"value": "synthetic-text"}, id="object"),
        pytest.param(["synthetic-text"], id="list"),
    ],
)
def test_r31_ticket_creation_requires_json_strings_for_text_fields(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    field: str,
    value: object,
) -> None:
    response = ticket_client.post(
        "/tickets", headers=client_headers, json={**valid_ticket_payload, field: value}
    )

    assert _validation_locations(response) == {("body", field)}


def test_r31_ticket_creation_accepts_valid_field_types(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    response = ticket_client.post("/tickets", headers=client_headers, json=valid_ticket_payload)

    assert response.status_code == 501
    assert response.json() == {"detail": {"code": "tickets_not_implemented"}}


@pytest.mark.parametrize(
    "client_id",
    [pytest.param(99999, id="missing"), pytest.param(2**63, id="outside-bigint")],
)
def test_r9_ticket_creation_support_rejects_unknown_client(
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    client_id: int,
) -> None:
    payload = {**valid_ticket_payload, "client_id": client_id}

    response = ticket_client.post("/tickets", headers=support_headers, json=payload)

    assert _validation_locations(response) == {("body", "client_id")}


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("category", "synthetic-unknown-category", id="unknown-category"),
        pytest.param("category", "accesos", id="category-case"),
        pytest.param("category", " Accesos", id="category-leading-space"),
        pytest.param("category", "Accesos ", id="category-trailing-space"),
        pytest.param("priority", "Normal", id="unknown-priority"),
        pytest.param("priority", "alta", id="priority-case"),
        pytest.param("priority", " Alta", id="priority-leading-space"),
        pytest.param("priority", "Alta ", id="priority-trailing-space"),
    ],
)
def test_r9_ticket_creation_requires_exact_catalog_values(
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    field: str,
    value: str,
) -> None:
    response = ticket_client.post(
        "/tickets", headers=support_headers, json={**valid_ticket_payload, field: value}
    )

    assert _validation_locations(response) == {("body", field)}


def test_r9_ticket_creation_rejects_stored_category_outside_initial_catalog(
    auth_context: tuple[TestClient, Engine],
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    _, engine = auth_context
    category = "synthetic-outside-initial-catalog"
    with engine.begin() as connection:
        connection.execute(Category.__table__.insert().values(name=category))

    response = ticket_client.post(
        "/tickets", headers=support_headers, json={**valid_ticket_payload, "category": category}
    )

    assert _validation_locations(response) == {("body", "category")}
    assert category not in response.text


def test_r9_ticket_creation_requires_the_initial_category_to_exist_in_postgres(
    auth_context: tuple[TestClient, Engine],
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    _, engine = auth_context
    with engine.begin() as connection:
        connection.execute(
            Category.__table__.delete().where(Category.name == valid_ticket_payload["category"])
        )

    response = ticket_client.post("/tickets", headers=support_headers, json=valid_ticket_payload)

    assert _validation_locations(response) == {("body", "category")}


def test_r9_ticket_creation_reports_all_invalid_references(
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    payload = {**valid_ticket_payload, "client_id": 99999, "category": "Otro", "priority": "Normal"}

    response = ticket_client.post("/tickets", headers=support_headers, json=payload)

    assert _validation_locations(response) == {
        ("body", "client_id"),
        ("body", "category"),
        ("body", "priority"),
    }


@pytest.mark.parametrize(
    ("invalid_values", "expected_fields"),
    [
        pytest.param(
            {"description": "", "client_id": 99999, "category": "Otro", "priority": "Normal"},
            {"description", "client_id", "category", "priority"},
            id="blank-description",
        ),
        pytest.param(
            {"client_id": "10001", "category": "Otro", "priority": "Normal"},
            {"client_id", "category", "priority"},
            id="wrong-client-type",
        ),
        pytest.param(
            {"category": None, "client_id": 99999, "priority": "Normal"},
            {"category", "client_id", "priority"},
            id="null-category",
        ),
    ],
)
def test_ticket_creation_combines_basic_and_reference_errors(
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    invalid_values: dict[str, object],
    expected_fields: set[str],
) -> None:
    response = ticket_client.post(
        "/tickets", headers=support_headers, json={**valid_ticket_payload, **invalid_values}
    )

    assert _validation_locations(response) == {("body", field) for field in expected_fields}
    assert len(response.json()["detail"]) == len(expected_fields)


def test_ticket_creation_combined_errors_hide_other_client_ids(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    payload = {**valid_ticket_payload, "description": "", "category": "Otro"}
    existing = ticket_client.post(
        "/tickets", headers=client_headers, json={**payload, "client_id": 10002}
    )
    missing = ticket_client.post(
        "/tickets", headers=client_headers, json={**payload, "client_id": 99999}
    )

    assert _validation_locations(existing) == {("body", "category"), ("body", "description")}
    assert missing.status_code == existing.status_code
    assert missing.json() == existing.json()


@pytest.mark.parametrize(
    ("category", "priority"),
    [
        ("Accesos", "Baja"),
        ("Conectividad", "Media"),
        ("Aplicaciones", "Alta"),
        ("Equipamiento", "Urgente"),
    ],
)
def test_r9_ticket_creation_support_accepts_seeded_references(
    ticket_client: TestClient,
    support_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
    category: str,
    priority: str,
) -> None:
    payload = {**valid_ticket_payload, "category": category, "priority": priority}

    response = ticket_client.post("/tickets", headers=support_headers, json=payload)

    assert response.status_code == 501
    assert response.json() == {"detail": {"code": "tickets_not_implemented"}}


def test_ticket_creation_hides_the_existence_of_other_client_ids(
    ticket_client: TestClient,
    client_headers: dict[str, str],
    valid_ticket_payload: dict[str, int | str],
) -> None:
    existing = ticket_client.post(
        "/tickets", headers=client_headers, json={**valid_ticket_payload, "client_id": 10002}
    )
    missing = ticket_client.post(
        "/tickets", headers=client_headers, json={**valid_ticket_payload, "client_id": 99999}
    )

    assert existing.status_code == missing.status_code
    assert existing.json() == missing.json()


def test_r9_ticket_creation_documents_catalogs() -> None:
    operation = app.openapi()["paths"]["/tickets"]["post"]
    schema = operation["requestBody"]["content"]["application/json"]["schema"]
    fields = schema["properties"]
    assert set(fields["category"]["enum"]) == {
        "Accesos", "Conectividad", "Aplicaciones", "Equipamiento",
    }
    assert fields["priority"]["enum"] == ["Baja", "Media", "Alta", "Urgente"]


@pytest.mark.parametrize("content", ["", '{"description":"synthetic-json-marker",'])
def test_ticket_creation_rejects_absent_or_malformed_json(
    ticket_client: TestClient, client_headers: dict[str, str], content: str
) -> None:
    response = ticket_client.post(
        "/tickets", headers={**client_headers, "Content-Type": "application/json"}, content=content
    )

    assert _validation_locations(response) == {("body",)}
    assert "synthetic-json-marker" not in response.text


@pytest.mark.parametrize(("role", "status_code"), [("anonymous", 401), ("operations", 403)])
def test_ticket_creation_authorizes_before_parsing_json(
    ticket_client: TestClient, role: str, status_code: int
) -> None:
    headers = {"Content-Type": "application/json"}
    if role == "operations":
        token = login_as(ticket_client, "operaciones-demo", "MDA_SEED_PASSWORD_OPERATIONS")
        headers["Authorization"] = f"Bearer {token}"

    response = ticket_client.post("/tickets", headers=headers, content="{")

    assert response.status_code == status_code
    code = "forbidden" if role == "operations" else "authentication_required"
    assert response.json() == {"detail": {"code": code}}


def test_ticket_creation_documents_required_body_and_validation_errors() -> None:
    schema = app.openapi()
    operation = schema["paths"]["/tickets"]["post"]
    body = operation["requestBody"]
    assert body["required"] is True
    payload = body["content"]["application/json"]["schema"]
    assert set(payload["required"]) == {"client_id", "category", "priority", "description"}
    fields = payload["properties"]
    assert fields["client_id"]["type"] == "integer"
    assert fields["client_id"]["exclusiveMinimum"] == 0
    for field in ("category", "priority", "description"):
        assert fields[field]["type"] == "string"
    assert fields["description"]["maxLength"] == 5000

    response = operation["responses"]["422"]["content"]["application/json"]["schema"]
    models = schema["components"]["schemas"]
    detail = models[response["$ref"].rsplit("/", 1)[-1]]["properties"]["detail"]
    assert detail["type"] == "array"
    error = models[detail["items"]["$ref"].rsplit("/", 1)[-1]]
    assert set(error["required"]) == {"type", "loc", "msg"}


def _validation_locations(response: Response) -> set[tuple[str | int, ...]]:
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert all(set(error) == {"type", "loc", "msg"} for error in errors)
    return {tuple(error["loc"]) for error in errors}
