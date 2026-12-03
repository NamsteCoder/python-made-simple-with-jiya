import os

os.environ.setdefault("EMS_SECRET_KEY", "test-key-for-automated-tests-only-0123456789")

import pytest

from app import database, settings


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Give every test its own empty database."""
    monkeypatch.setattr(settings, "DB_FILE", str(tmp_path / "test.db"))
    database.create_tables()
