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
