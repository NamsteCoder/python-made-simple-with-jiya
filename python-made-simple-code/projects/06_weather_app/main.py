"""Weather App: type a city, get the weather. Data by Open-Meteo.com."""

import logging

from weather import cache, client, report

DAYS = 3


def weather_for(city):
    """Return (place, forecast, from_cache) for a city name."""
    key = city.strip().lower()
    saved = cache.get(key)
    if saved is not None:
        return saved["place"], saved["forecast"], True

    place = client.find_city(city)
    forecast = client.fetch_forecast(place["latitude"], place["longitude"], DAYS)
    cache.put(key, {"place": place, "forecast": forecast})
    return place, forecast, False


def main():
    logging.basicConfig(
        filename="weather.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
    )
    print("WEATHER APP  (press Enter on an empty line to quit)")
    while True:
        city = input("\nCity: ").strip()
        if city == "":
            print("Goodbye!")
            break
        try:
            place, forecast, from_cache = weather_for(city)
        except client.CityNotFoundError as error:
            print(f"{error}. Check the spelling.")
        except client.WeatherError as error:
            logging.getLogger(__name__).error("Lookup of %r failed: %s", city, error)
            print(f"Sorry: {error}.")
        else:
            print(report.format_report(place, forecast, from_cache))


if __name__ == "__main__":
    main()
