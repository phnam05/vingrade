"""The database steps produce exactly the tables that the code expects."""

from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from fastapi import FastAPI

from vingrade.data.database import make_engine
from vingrade.data.tables import metadata


def test_migrations_match_the_tables(app: FastAPI) -> None:
    with app.state.engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), metadata) == []


def test_addresses_from_hosting_services_work() -> None:
    engine = make_engine("postgres://someone@db.example.com/vingrade")

    assert engine.url.drivername == "postgresql+psycopg"
    assert engine.url.host == "db.example.com"
