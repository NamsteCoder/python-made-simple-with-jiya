"""Turn weather data into text for the screen. Nothing here uses the network."""

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def describe(code):
    """Return words for a weather code."""
    return WEATHER_CODES.get(code, f"Unknown conditions (code {code})")


def advice(forecast):
    """Return one line of practical advice for today."""
    today = forecast["days"][0]
    if today["rain"] is not None and today["rain"] >= 60:
        return "Carry an umbrella today."
    if today["high"] >= 35:
        return "It will be hot. Drink plenty of water."
    if today["low"] <= 10:
        return "It will be cold. Take something warm."
    return "A pleasant day."


def format_report(place, forecast, from_cache=False):
    """Return the whole report as one string."""
    now = forecast["current"]
    where = place["name"]
    if place["country"]:
        where += f", {place['country']}"
    lines = [
        f"Weather for {where}" + (" (saved copy)" if from_cache else ""),
        f"Now: {now['temperature']} C, {describe(now['code']).lower()}",
        f"Humidity {now['humidity']}%, wind {now['wind']} km/h",
        "",
        f"{'Date':<12}{'High':>6}{'Low':>6}{'Rain':>6}  Conditions",
    ]
    for day in forecast["days"]:
        rain = "-" if day["rain"] is None else f"{day['rain']}%"
        lines.append(
            f"{day['date']:<12}{day['high']:>6}{day['low']:>6}{rain:>6}  {describe(day['code'])}"
        )
    lines.append("")
    lines.append(advice(forecast))
    return "\n".join(lines)
