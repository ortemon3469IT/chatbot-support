import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config

from tests.conftest import TEST_SECRET_KEY

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_TABLES = {"users", "sessions", "messages", "alembic_version"}


def test_migrations_create_schema_on_empty_database(tmp_path, monkeypatch) -> None:
    database_file = tmp_path / "migrated.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{database_file}")
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET_KEY)
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(PROJECT_ROOT / "alembic"))

    command.upgrade(config, "head")

    with sqlite3.connect(database_file) as connection:
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert EXPECTED_TABLES <= tables
