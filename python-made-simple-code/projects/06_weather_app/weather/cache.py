"""Remember recent answers in a file, so the service is not asked again too soon."""

import json
import time

CACHE_FILE = "weather_cache.json"
MAX_AGE_SECONDS = 600


def _load(path):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def get(key, path=CACHE_FILE, now=None):
    """Return the saved value for key, or None if there is none or it is too old."""
    now = time.time() if now is None else now
    entry = _load(path).get(key)
    if entry is None or now - entry["saved_at"] > MAX_AGE_SECONDS:
        return None
    return entry["value"]


def put(key, value, path=CACHE_FILE, now=None):
    """Save a value under key, with the time it was saved."""
    now = time.time() if now is None else now
    entries = _load(path)
    entries[key] = {"saved_at": now, "value": value}
    with open(path, "w", encoding="utf-8") as file:
        json.dump(entries, file, indent=2)
