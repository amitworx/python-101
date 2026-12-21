"""Exercise 10.3: describe a weather API response with TypedDict."""

from typing import NotRequired, TypedDict


class Current(TypedDict):
    temp_c: float
    humidity: int
    condition: str


class WeatherResponse(TypedDict):
    city: str
    current: Current
    alerts: NotRequired[list[str]]


def summarise(data: WeatherResponse) -> str:
    now = data["current"]
    text = f"{data['city']}: {now['temp_c']:.0f}°C, {now['condition'].lower()}, humidity {now['humidity']}%"
    alerts = data.get("alerts", [])
    if alerts:
        text += f" ⚠ {len(alerts)} alert(s): " + "; ".join(alerts)
    return text


if __name__ == "__main__":
    sample: WeatherResponse = {
        "city": "Jaipur",
        "current": {"temp_c": 31.4, "humidity": 22, "condition": "Sunny"},
    }
    print(summarise(sample))
