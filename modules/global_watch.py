import requests
import json
import os
import subprocess
from datetime import datetime, timezone

BASE = "https://api.open-meteo.com/v1/forecast"

STATIONS = {
    "Antarctica": {
        "McMurdo": (-77.85, 166.67),
        "South Pole": (-90.0, 0.0),
        "Vostok": (-78.46, 106.84),
    },
    "Americas": {
        "New York": (40.71, -74.01),
        "Miami": (25.76, -80.19),
        "Los Angeles": (34.05, -118.24),
        "Manaus": (-3.12, -60.02),
        "Buenos Aires": (-34.60, -58.38),
    },
    "Worldwide": {
        "Selkirk": (55.55, -2.84),
        "London": (51.51, -0.13),
        "Nairobi": (-1.29, 36.82),
        "Tokyo": (35.68, 139.69),
        "Fiji": (-18.14, 178.44),
    }
}

DATA_DIR = "data"
HISTORY = os.path.join(DATA_DIR, "global_alerts.json")


def get_weather(name, coords):
    lat, lon = coords

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "precipitation,wind_speed_10m,"
            "wind_gusts_10m,weather_code"
        ),
        "daily": (
            "temperature_2m_max,precipitation_sum,"
            "precipitation_probability_max,"
            "wind_gusts_10m_max"
        ),
        "forecast_days": 1,
        "timezone": "auto"
    }

    response = requests.get(BASE, params=params, timeout=25)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    daily = data["daily"]

    return {
        "name": name,
        "temperature": current.get("temperature_2m"),
        "humidity": current.get("relative_humidity_2m"),
        "wind": current.get("wind_speed_10m"),
        "gust": current.get("wind_gusts_10m"),
        "rain": daily.get("precipitation_sum", [None])[0],
        "rain_chance": daily.get(
            "precipitation_probability_max", [None]
        )[0],
        "max_temp": daily.get("temperature_2m_max", [None])[0],
        "max_gust": daily.get("wind_gusts_10m_max", [None])[0],
        "time": current.get("time")
    }


def detect_alerts(weather, polar=False):
    alerts = []
    name = weather["name"]

    gust = weather.get("max_gust")
    rain = weather.get("rain")
    max_temp = weather.get("max_temp")

    if gust is not None and gust >= 70:
        alerts.append(
            f"STRONG WIND WATCH: {name}, gusts up to {gust} km/h"
        )

    if rain is not None and rain >= 50:
        alerts.append(
            f"HEAVY RAIN WATCH: {name}, forecast {rain} mm"
        )

    if not polar and max_temp is not None and max_temp >= 38:
        alerts.append(
            f"EXTREME HEAT WATCH: {name}, forecast {max_temp} C"
        )

    return alerts


def save_alerts(alerts):
    os.makedirs(DATA_DIR, exist_ok=True)

    history = []
    if os.path.exists(HISTORY):
        try:
            with open(HISTORY, "r") as file:
                history = json.load(file)
        except (json.JSONDecodeError, OSError):
            history = []

    existing = {
        item.get("message") for item in history
    }

    new_alerts = []

    for alert in alerts:
        if alert not in existing:
            item = {
                "time": datetime.now(timezone.utc).isoformat(),
                "message": alert
            }
            history.append(item)
            new_alerts.append(alert)

    history = history[-500:]

    with open(HISTORY, "w") as file:
        json.dump(history, file, indent=2)

    return new_alerts


def notify_phone(alerts):
    for alert in alerts:
        try:
            subprocess.run(
                [
                    "termux-notification",
                    "--title", "STARCORE WEATHER ALERT",
                    "--content", alert,
                    "--priority", "high"
                ],
                timeout=10,
                check=False
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass


def run_watch(region="Worldwide"):
    region = region.title()

    if region == "World":
        region = "Worldwide"

    if region not in STATIONS:
        return "Unknown region."

    output = [
        "STARCORE GLOBAL WEATHER WATCH",
        f"Region: {region}",
        "Source: Open-Meteo",
        "-" * 35
    ]

    alerts = []

    for name, coords in STATIONS[region].items():
        polar = region == "Antarctica"

        try:
            weather = get_weather(name, coords)

            output.append(
                f"\n{name}\n"
                f"Temperature: {weather['temperature']} C\n"
                f"Wind: {weather['wind']} km/h\n"
                f"Gusts: {weather['gust']} km/h\n"
                f"Rain forecast: {weather['rain']} mm\n"
                f"Rain chance: {weather['rain_chance']}%"
            )

            alerts.extend(detect_alerts(weather, polar))

        except (requests.RequestException, ValueError, KeyError) as error:
            output.append(f"\n{name}: DATA ERROR - {error}")

    new_alerts = save_alerts(alerts)

    if new_alerts:
        output.append("\nWEATHER WARNINGS:")
        output.extend(new_alerts)
        notify_phone(new_alerts)
    else:
        output.append("\nNo new threshold alerts detected.")

    output.append(
        "\nForecast screening only; not an official emergency warning."
    )

    return "\n".join(output)


def alert_history():
    if not os.path.exists(HISTORY):
        return "No STARCORE alerts recorded yet."

    try:
        with open(HISTORY, "r") as file:
            history = json.load(file)
    except (OSError, json.JSONDecodeError):
        return "Could not read alert history."

    if not history:
        return "No alerts recorded."

    return "\n".join(
        f"{item['time']} - {item['message']}"
        for item in history[-20:]
    )


def create_ruth_alert(message="STARCORE alert test for Ruth"):
    message = message.strip() or "STARCORE alert test for Ruth"
    alert = f"RUTH ALERT: {message}"

    try:
        save_alerts([alert])
    except (OSError, TypeError, ValueError) as error:
        return f"Could not save Ruth alert: {error}"

    try:
        result = subprocess.run(
            [
                "termux-notification",
                "--title", "STARCORE PERSONAL ALERT",
                "--content", alert,
                "--priority", "high"
            ],
            timeout=10,
            check=False
        )

        if result.returncode == 0:
            return f"Ruth alert saved and notification requested: {alert}"

        return f"Ruth alert saved, but Android notification returned code {result.returncode}."

    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        return f"Ruth alert saved, but notification failed: {error}"
