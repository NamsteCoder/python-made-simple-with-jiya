import os

os.environ.setdefault("SHOP_SECRET_KEY", "test-key-for-automated-tests-only-0123456789")

import pytest

from app import catalog, database, settings


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Give every test its own empty database."""
    monkeypatch.setattr(settings, "DB_FILE", str(tmp_path / "test.db"))
    database.create_tables()


@pytest.fixture
def shop():
    """Two customers and three products. Return their ids."""
    return {
        "asha": database.create_user("asha@example.com", "hash"),
        "ravi": database.create_user("ravi@example.com", "hash"),
        "book": catalog.create_product("Book", "A good one.", 49900, 10),
        "stand": catalog.create_product("Laptop stand", "Folds flat.", 129900, 3),
        "pack": catalog.create_product("Sticker pack", "Twelve stickers.", 9900, 100),
    }
