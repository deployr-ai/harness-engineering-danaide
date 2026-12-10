import pytest
from auth_helpers import login_as, ticket_rows
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.main import app
from app.models import Client


@pytest.fixture
def list_context(
    auth_context: tuple[TestClient, Engine], valid_ticket_payload: dict[str, int | str]
) -> tuple[TestClient, Engine, dict[str, dict[str, str]], list[dict]]:
    client, engine = auth_context
    headers = {}
    for username, password_name in (
        ("cliente-10001", "MDA_SEED_PASSWORD_CLIENT_10001"),
        ("cliente-10002", "MDA_SEED_PASSWORD_CLIENT_10002"),
        ("soporte-demo", "MDA_SEED_PASSWORD_SUPPORT"),
    ):
        token = login_as(client, username, password_name)
        headers[username] = {"Authorization": f"Bearer {token}"}

    tickets = []
    for client_id, category, priority in (
        (10001, "Accesos", "Alta"),
        (10002, "Conectividad", "Urgente"),
        (10001, "Aplicaciones", "Baja"),
    ):
        created = client.post(
            "/tickets",
            headers=headers[f"cliente-{client_id}"],
            json={
                **valid_ticket_payload,
                "client_id": client_id,
                "category": category,
                "priority": priority,
            },
        )
        assert created.status_code == 201
        tickets.append(created.json())

    return client, engine, headers, tickets


def assert_ticket_list(response, expected_tickets: list[dict]) -> None:
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == len(expected_tickets)
    assert sorted(body["items"], key=lambda ticket: ticket["id"]) == expected_tickets


@pytest.mark.parametrize("client_id", [10001, 10002])
def test_r17_ticket_list_contains_only_own_tickets_and_total(list_context, client_id: int) -> None:
    client, engine, headers, tickets = list_context
    before = ticket_rows(engine)
    queries = []

    def record_ticket_queries(_connection, _cursor, statement, parameters, *_args):
        if "FROM tickets" in statement:
            queries.append((statement, parameters))

    event.listen(Engine, "before_cursor_execute", record_ticket_queries)
    try:
        response = client.get("/tickets", headers=headers[f"cliente-{client_id}"])
    finally:
        event.remove(Engine, "before_cursor_execute", record_ticket_queries)

    assert_ticket_list(response, [ticket for ticket in tickets if ticket["client_id"] == client_id])
    assert queries
    for statement, parameters in queries:
        assert "tickets.client_id =" in statement.partition("WHERE")[2]
        assert client_id in parameters.values()
    assert ticket_rows(engine) == before


def test_r18_ticket_list_includes_all_clients_for_support(list_context) -> None:
    client, _engine, headers, tickets = list_context

    response = client.get("/tickets", headers=headers["soporte-demo"])

    assert_ticket_list(response, tickets)


@pytest.mark.parametrize(
    ("username", "client_id"),
    [("cliente-10001", 10001), ("soporte-demo", 10001), ("soporte-demo", 10002)],
)
def test_r20_ticket_list_filters_by_allowed_client_id(list_context, username: str, client_id: int) -> None:
    client, _engine, headers, tickets = list_context

    response = client.get("/tickets", headers=headers[username], params={"client_id": client_id})

    assert_ticket_list(response, [ticket for ticket in tickets if ticket["client_id"] == client_id])


@pytest.mark.parametrize("client_id", [10002, 99999, 2**63, pytest.param("9" * 5000, id="oversized-decimal")])
def test_r20_ticket_list_denies_foreign_client_without_querying_tickets_or_clients(
    list_context, client_id: int | str
) -> None:
    client, _engine, headers, _tickets = list_context
    queries = []

    def record_data_queries(_connection, _cursor, statement, *_args):
        if "FROM tickets" in statement or "FROM clients" in statement:
            queries.append(statement)

    event.listen(Engine, "before_cursor_execute", record_data_queries)
    try:
        response = client.get(
            "/tickets", headers=headers["cliente-10001"], params={"client_id": client_id}
        )
    finally:
        event.remove(Engine, "before_cursor_execute", record_data_queries)

    assert response.status_code == 403
    assert response.json() == {"detail": {"code": "forbidden"}}
    assert queries == []


@pytest.mark.parametrize("client_id", [99999, 2**63, pytest.param("9" * 5000, id="oversized-decimal")])
def test_r29_ticket_list_support_rejects_unknown_client_without_querying_tickets(
    list_context, client_id: int | str
) -> None:
    client, _engine, headers, _tickets = list_context
    ticket_queries = []

    def record_ticket_queries(_connection, _cursor, statement, *_args):
        if "FROM tickets" in statement:
            ticket_queries.append(statement)

    event.listen(Engine, "before_cursor_execute", record_ticket_queries)
    try:
        response = client.get(
            "/tickets", headers=headers["soporte-demo"], params={"client_id": client_id}
        )
    finally:
        event.remove(Engine, "before_cursor_execute", record_ticket_queries)

    assert response.status_code == 422
    body = response.json()
    assert set(body) == {"detail"}
    (error,) = body["detail"]
    assert error["loc"] == ["query", "client_id"]
    assert set(error) == {"type", "loc", "msg"}
    assert str(client_id) not in response.text
    assert ticket_queries == []


def test_r29_ticket_list_support_accepts_existing_client_without_tickets(list_context) -> None:
    client, engine, headers, _tickets = list_context
    client_id = 2**63 - 1
    with engine.begin() as connection:
        connection.execute(Client.__table__.insert().values(id=client_id))

    response = client.get("/tickets", headers=headers["soporte-demo"], params={"client_id": client_id})

    assert_ticket_list(response, [])


@pytest.mark.parametrize("client_id", ["", "0", "-1", "10001.0", "invalid"])
def test_ticket_list_rejects_invalid_client_id(list_context, client_id: str) -> None:
    client, _engine, headers, _tickets = list_context

    response = client.get("/tickets", headers=headers["soporte-demo"], params={"client_id": client_id})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "client_id"]
    assert set(response.json()["detail"][0]) == {"type", "loc", "msg"}


def test_ticket_list_authenticates_and_authorizes_before_validating_client_id(auth_context) -> None:
    client, _engine = auth_context
    token = login_as(client, "operaciones-demo", "MDA_SEED_PASSWORD_OPERATIONS")

    unauthenticated = client.get("/tickets", params={"client_id": "invalid"})
    forbidden = client.get(
        "/tickets", headers={"Authorization": f"Bearer {token}"}, params={"client_id": "invalid"}
    )

    assert unauthenticated.status_code == 401
    assert forbidden.status_code == 403


def test_ticket_list_documents_response_and_optional_client_filter() -> None:
    schema = app.openapi()
    operation = schema["paths"]["/tickets"]["get"]
    (client_filter,) = [parameter for parameter in operation["parameters"] if parameter["name"] == "client_id"]

    assert client_filter["in"] == "query"
    assert not client_filter["required"]
    responses = operation["responses"]
    assert "422" in responses
    assert "501" not in responses
    response_ref = responses["200"]["content"]["application/json"]["schema"]["$ref"]
    properties = schema["components"]["schemas"][response_ref.rsplit("/", 1)[-1]]["properties"]
    assert properties["items"]["items"] == {"$ref": "#/components/schemas/TicketResponse"}
    assert properties["total"]["type"] == "integer"
