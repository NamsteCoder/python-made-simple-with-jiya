"""All configuration, read once from the environment (Chapter 59)."""

import os

from dotenv import load_dotenv

load_dotenv()


class SettingsError(Exception):
    """Raised when the configuration is missing or invalid."""


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise SettingsError(f"Environment variable {name} is not set. See .env.example")
    return value


SECRET_KEY = _required("EMS_SECRET_KEY")
if len(SECRET_KEY) < 32:
    raise SettingsError("EMS_SECRET_KEY must be at least 32 characters long")

DB_FILE = os.getenv("EMS_DB_FILE", "employees.db")
TOKEN_MINUTES = int(os.getenv("EMS_TOKEN_MINUTES", "30"))
