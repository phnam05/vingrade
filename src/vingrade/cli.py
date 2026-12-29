"""Commands for the team: `uv run vingrade --help`."""

import argparse
import os
from collections.abc import Sequence
from pathlib import Path

import uvicorn

from vingrade.data.database import SqlUnitOfWork, make_engine, make_sessions, migrate
from vingrade.grading import accounts
from vingrade.grading.errors import RuleError
from vingrade.web.deps import utc_now
from vingrade.web.settings import Settings

DEV_DATABASE = Path(".devdb")
DEV_ADDRESS = "http://127.0.0.1:8000"


def use_development_database() -> None:
    """Without DATABASE_URL, use a private PostgreSQL in the folder `.devdb`."""
    if "DATABASE_URL" in os.environ:
        return
    try:
        import pixeltable_pgserver
    except ImportError:
        raise SystemExit("Set DATABASE_URL to the address of a PostgreSQL database.") from None
    # The server stops by itself when the last program using it ends.
    server = pixeltable_pgserver.get_server(DEV_DATABASE.resolve())
    os.environ["DATABASE_URL"] = server.get_uri()
    os.environ.setdefault("VINGRADE_SECURE_COOKIES", "0")
    os.environ.setdefault("VINGRADE_PUBLIC_URL", DEV_ADDRESS)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="vingrade")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("dev", help="start the app on this computer, with its own database")
    commands.add_parser("migrate", help="create or update the database tables")
    create = commands.add_parser("create-instructor", help="create an instructor account")
    create.add_argument("email")
    create.add_argument("name")
    link = commands.add_parser("reset-link", help="make a new password link for any account")
    link.add_argument("email")
    options = parser.parse_args(arguments)

    use_development_database()
    settings = Settings.from_env()
    engine = make_engine(settings.database_url)
    migrate(engine)
    if options.command == "dev":
        # No access log: it would contain the secret part of password links.
        uvicorn.run(
            "vingrade.web.app:app", port=8000, reload=True, reload_dirs=["src"], access_log=False
        )
    elif options.command in ("create-instructor", "reset-link"):
        try:
            with SqlUnitOfWork(make_sessions(engine)) as uow:
                if options.command == "create-instructor":
                    new = accounts.create_instructor(uow, options.email, options.name, utc_now())
                else:
                    new = accounts.link_from_team(uow, options.email, utc_now())
        except RuleError as error:
            raise SystemExit(str(error)) from None
        print(f"Send this link to {new.user.name}. It works once and is a secret:")
        print(f"{settings.public_url or DEV_ADDRESS}/link/{new.token}")
    engine.dispose()
