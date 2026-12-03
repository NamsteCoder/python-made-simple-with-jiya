"""Talk to the Open-Meteo web services. All network code lives here."""

import functools
import logging
import time

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10
RETRY_ATTEMPTS = 3
RETRY_DELAY = 1.0

logger = logging.getLogger(__name__)


class WeatherError(Exception):
    """Raised when the weather cannot be fetched or understood."""


class CityNotFoundError(WeatherError):
    """Raised when the geocoding service knows no such place."""


class TemporaryError(WeatherError):
    """A failure that may succeed if tried again: timeout, no connection, 5xx."""


def retry(function):
    """Call the function again, after a pause, if it raises TemporaryError."""

    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                return function(*args, **kwargs)
            except TemporaryError as error:
                logger.warning("Attempt %s of %s failed: %s", attempt, RETRY_ATTEMPTS, error)
                if attempt == RETRY_ATTEMPTS:
                    raise
                time.sleep(RETRY_DELAY)

    return wrapper


@retry
def get_json(url, params, get=requests.get):
    """Send one GET request and return the decoded JSON."""
    try:
        response = get(url, params=params, timeout=TIMEOUT)
    except requests.Timeout:
        raise TemporaryError("The weather service did not answer in time") from None
    except requests.ConnectionError:
        raise TemporaryError("Could not connect. Check your internet connection") from None

    if response.status_code >= 500:
        raise TemporaryError(f"The weather service has a problem ({response.status_code})")
    if response.status_code >= 400:
        raise WeatherError(f"The request was refused ({response.status_code})")
    try:
        return response.json()
    except requests.JSONDecodeError:
        raise WeatherError("The weather service sent an unreadable reply") from None


def find_city(name, get=requests.get):
    """Return {'name', 'country', 'latitude', 'longitude'} for a place name."""
    data = get_json(GEOCODE_URL, {"name": name, "count": 1, "language": "en"}, get=get)
    results = data.get("results") or []
    if not results:
        raise CityNotFoundError(f"No place called '{name}' was found")
    place = results[0]
    try:
        return {
            "name": place["name"],
            "country": place.get("country", ""),
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }
    except KeyError as error:
        raise WeatherError(f"The reply is missing {error}") from None


def fetch_forecast(latitude, longitude, days=3, get=requests.get):
    """Return the current weather and a daily forecast, in a simple shape."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
        "precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": days,
    }
    return simplify(get_json(FORECAST_URL, params, get=get))


def simplify(data):
    """Pick the values we need out of the service's reply."""
    try:
        current = data["current"]
        daily = data["daily"]
        return {
            "current": {
                "time": current["time"],
                "temperature": current["temperature_2m"],
                "humidity": current["relative_humidity_2m"],
                "wind": current["wind_speed_10m"],
                "code": current["weather_code"],
            },
            "days": [
                {"date": day, "code": code, "high": high, "low": low, "rain": rain}
                for day, code, high, low, rain in zip(
                    daily["time"],
                    daily["weather_code"],
                    daily["temperature_2m_max"],
                    daily["temperature_2m_min"],
                    daily["precipitation_probability_max"],
                )
            ],
        }
    except (KeyError, TypeError) as error:
        raise WeatherError(f"The reply was not in the expected form: {error}") from None
