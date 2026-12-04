from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine

from app.database import get_database_url


@pytest.fixture(scope="session")
def migrated_engine() -> Iterator[Engine]:
    engine = create_engine(get_database_url())
    existing_tables = inspect(engine).get_table_names(schema="public")
    assert not existing_tables, (
        "The PostgreSQL test database must be empty before the migration test; "
        "run `docker compose --profile test down` and retry."
    )

    command.upgrade(Config("alembic.ini"), "head")
    yield engine
    engine.dispose()


@pytest.fixture
def isolated_engine(request: pytest.FixtureRequest) -> Iterator[Engine]:
    """Give each persistence test an empty database and remove its rows afterward."""
    database_name = get_database_url().database
    _require_test_database(database_name)

    engine: Engine = request.getfixturevalue("migrated_engine")
    _clear_test_data(engine)
    try:
        yield engine
    finally:
        _clear_test_data(engine)


def _require_test_database(database_name: str | None) -> None:
    if not database_name or not database_name.endswith("_test"):
        raise RuntimeError(
            "isolated_engine may only clean a database whose name ends in '_test'"
        )


def _clear_test_data(engine: Engine) -> None:
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "TRUNCATE TABLE sessions, tickets, identities, categories, clients "
            "RESTART IDENTITY CASCADE"
        )
