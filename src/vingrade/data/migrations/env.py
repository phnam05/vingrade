"""Alembic calls this file to run the migrations on the engine it is given."""

from alembic import context

from vingrade.data.tables import metadata

with context.config.attributes["engine"].connect() as connection:
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()
