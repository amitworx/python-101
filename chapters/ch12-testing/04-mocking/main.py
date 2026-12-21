"""Chapter 12.4: code that talks to the outside world, and how to test it.

Run it (needs internet; the tests don't):
    uv run chapters/ch12-testing/04-mocking/main.py
"""

import json
import urllib.request
from collections.abc import Callable
from datetime import datetime

API = "https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m"


def fetch_json(url: str, timeout: float = 10) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.load(response)


def current_temperature(
    lat: float, lon: float, fetch: Callable[[str], dict] = fetch_json
) -> float:
    data = fetch(API.format(lat=lat, lon=lon))
    return data["current"]["temperature_2m"]


def greeting(now: Callable[[], datetime] = datetime.now) -> str:
    hour = now().hour
    if hour < 12:
        return "Good morning"
    return "Good afternoon" if hour < 17 else "Good evening"


class Notifier:
    def __init__(self, send: Callable[[str, str], None]) -> None:
        self.send = send

    def heat_alert(self, city: str, temp: float, to: str) -> bool:
        if temp < 40:
            return False
        self.send(to, f"Heat alert for {city}: {temp:.0f}°C. Stay indoors 12–4 pm.")
        return True


def main() -> None:
    try:
        temp = current_temperature(26.91, 75.79)
        print(f"{greeting()}! Jaipur is {temp}°C right now.")
    except OSError as error:
        print("No network:", error)


if __name__ == "__main__":
    main()
