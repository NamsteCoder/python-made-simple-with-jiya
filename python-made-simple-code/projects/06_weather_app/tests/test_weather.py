import pytest
import requests

from weather import cache, client, report

GEOCODE_REPLY = {
    "results": [
        {"name": "Pune", "country": "India", "latitude": 18.52, "longitude": 73.86}
    ]
}
FORECAST_REPLY = {
    "current": {
        "time": "2026-12-03T06:30",
        "temperature_2m": 19.4,
        "relative_humidity_2m": 62,
        "wind_speed_10m": 6.5,
        "weather_code": 1,
    },
    "daily": {
        "time": ["2026-12-03", "2026-12-04", "2026-12-05"],
        "weather_code": [1, 3, 61],
        "temperature_2m_max": [29.8, 30.1, 27.5],
        "temperature_2m_min": [14.2, 15.0, 16.3],
        "precipitation_probability_max": [0, 10, 70],
    },
}


class FakeResponse:
    def __init__(self, data, status_code=200):
        self.data = data
        self.status_code = status_code

    def json(self):
        if self.data is None:
            raise requests.JSONDecodeError("bad", "", 0)
        return self.data


class FakeGet:
    """Stands in for requests.get. Gives its replies one after another."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, url, params=None, timeout=None):
        self.calls.append((url, params, timeout))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    """Make the pause between retries zero, so the tests run instantly."""
    monkeypatch.setattr(client, "RETRY_DELAY", 0)


def test_find_city_returns_name_and_coordinates():
    get = FakeGet(FakeResponse(GEOCODE_REPLY))
    place = client.find_city("pune", get=get)
    assert place == {"name": "Pune", "country": "India", "latitude": 18.52, "longitude": 73.86}
    url, params, timeout = get.calls[0]
    assert params["name"] == "pune"
    assert timeout == client.TIMEOUT


@pytest.mark.parametrize("reply", [{}, {"results": []}])
def test_unknown_city_raises_city_not_found(reply):
    with pytest.raises(client.CityNotFoundError):
        client.find_city("Atlantis", get=FakeGet(FakeResponse(reply)))


def test_forecast_is_simplified():
    forecast = client.fetch_forecast(18.52, 73.86, get=FakeGet(FakeResponse(FORECAST_REPLY)))
    assert forecast["current"]["temperature"] == 19.4
    assert len(forecast["days"]) == 3
    assert forecast["days"][2] == {
        "date": "2026-12-05", "code": 61, "high": 27.5, "low": 16.3, "rain": 70,
    }


def test_timeout_is_retried_and_then_succeeds():
    get = FakeGet(requests.Timeout(), requests.Timeout(), FakeResponse(GEOCODE_REPLY))
    assert client.find_city("Pune", get=get)["name"] == "Pune"
    assert len(get.calls) == 3


def test_gives_up_after_three_failures():
    get = FakeGet(requests.ConnectionError(), requests.ConnectionError(), requests.ConnectionError())
    with pytest.raises(client.WeatherError):
        client.find_city("Pune", get=get)
    assert len(get.calls) == 3


def test_client_error_is_not_retried():
    get = FakeGet(FakeResponse({"error": True}, status_code=400))
    with pytest.raises(client.WeatherError):
        client.find_city("Pune", get=get)
    assert len(get.calls) == 1


@pytest.mark.parametrize("reply", [None, {"current": {}}, {"daily": {}}, []])
def test_strange_replies_become_weather_errors(reply):
    with pytest.raises(client.WeatherError):
        client.fetch_forecast(1, 2, get=FakeGet(FakeResponse(reply)))


def test_cache_returns_fresh_values_and_forgets_old_ones(tmp_path):
    path = tmp_path / "cache.json"
    cache.put("pune", {"temp": 19}, path=path, now=1000)
    assert cache.get("pune", path=path, now=1000 + 599) == {"temp": 19}
    assert cache.get("pune", path=path, now=1000 + 601) is None
    assert cache.get("kochi", path=path, now=1000) is None


def test_damaged_cache_file_is_treated_as_empty(tmp_path):
    path = tmp_path / "cache.json"
    path.write_text("{not json", encoding="utf-8")
    assert cache.get("pune", path=path) is None


def test_report_contains_the_key_facts():
    place = {"name": "Pune", "country": "India", "latitude": 18.52, "longitude": 73.86}
    forecast = client.simplify(FORECAST_REPLY)
    text = report.format_report(place, forecast)
    assert "Weather for Pune, India" in text
    assert "19.4 C, mainly clear" in text
    assert "Slight rain" in text


@pytest.mark.parametrize(
    "rain, high, low, expected",
    [(70, 30, 20, "umbrella"), (0, 38, 25, "hot"), (0, 20, 5, "cold"), (10, 28, 18, "pleasant")],
)
def test_advice(rain, high, low, expected):
    forecast = {"days": [{"rain": rain, "high": high, "low": low}]}
    assert expected in report.advice(forecast)


def test_unknown_weather_code_is_described_safely():
    assert "code 123" in report.describe(123)
