import json
import requests
import subprocess
from pathlib import Path

FEED_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"
HISTORY_FILE = Path("data/earthquake_alert_history.json")


def send_alert(title, message):
    try:
        subprocess.run(
            ["termux-notification", "--title", title, "--content", message],
            check=True,
            timeout=15,
        )
        print(f"PHONE ALERT SENT: {message}")
    except Exception as exc:
        print(f"Notification error: {exc}")


def check_earthquake_alerts():
    print("\nSTARCORE — EARTHQUAKE ALERT SYSTEM")
    print("Checking USGS magnitude 4.5+ feed...")
    print("-" * 45)

    try:
        response = requests.get(FEED_URL, timeout=25)
        response.raise_for_status()
        features = response.json().get("features", [])
    except Exception as exc:
        print(f"USGS connection error: {exc}")
        return

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        history = json.loads(HISTORY_FILE.read_text())
        if not isinstance(history, list):
            history = []
    except (FileNotFoundError, json.JSONDecodeError):
        history = []

    known_ids = set(history)
    new_ids = []

    for event in sorted(
        features,
        key=lambda item: item.get("properties", {}).get("time") or 0
    ):
        props = event.get("properties") or {}
        event_id = event.get("id")
        magnitude = props.get("mag")

        if not event_id or magnitude is None:
            continue

        if event_id in known_ids:
            continue

        magnitude = float(magnitude)
        place = props.get("place") or "Unknown location"

        if magnitude >= 7.0:
            level = "CRITICAL"
        elif magnitude >= 6.0:
            level = "MAJOR"
        elif magnitude >= 5.0:
            level = "STRONG"
        else:
            level = "MODERATE"

        message = f"M{magnitude:.1f} {level}: {place}"
        print(message)
        send_alert("STARCORE EARTHQUAKE ALERT", message)
        new_ids.append(event_id)

    all_ids = [
        event.get("id")
        for event in features
        if event.get("id")
    ]

    HISTORY_FILE.write_text(
        json.dumps((history + all_ids)[-2000:], indent=2)
    )

    print("-" * 45)
    print(f"New alert notifications: {len(new_ids)}")
    print("Previously recorded earthquakes will not alert again.")
    print("Source: USGS Earthquake Hazards Program")


if __name__ == "__main__":
    check_earthquake_alerts()
