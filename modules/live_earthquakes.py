
"""
STARCORE — Live Earthquake Monitor
Source: USGS real-time GeoJSON feed
"""

import json
import urllib.request
from datetime import datetime, timezone

FEED_URL = (
    "https://earthquake.usgs.gov/earthquakes/feed/"
    "v1.0/summary/all_day.geojson"
)


def fetch_earthquakes():
    """Fetch recent earthquake events from the USGS feed."""

    request = urllib.request.Request(
        FEED_URL,
        headers={"User-Agent": "STARCORE-AI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    events = []

    for feature in data.get("features", []):
        properties = feature.get("properties", {})
        coordinates = feature.get("geometry", {}).get(
            "coordinates", []
        )

        if len(coordinates) < 3:
            continue

        timestamp = properties.get("time")

        event_time = (
            datetime.fromtimestamp(
                timestamp / 1000,
                tz=timezone.utc
            ).strftime("%Y-%m-%d %H:%M UTC")
            if timestamp else "Unknown"
        )

        events.append({
            "magnitude": properties.get("mag"),
            "location": properties.get("place", "Unknown"),
            "time": event_time,
            "depth_km": coordinates[2],
            "latitude": coordinates[1],
            "longitude": coordinates[0],
            "source": "USGS",
            "event_url": properties.get("url", "")
        })

    return {
        "source": "USGS",
        "feed_title": data.get("metadata", {}).get("title"),
        "retrieved_utc": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "event_count": len(events),
        "events": sorted(
            events,
            key=lambda event: event["magnitude"] or 0,
            reverse=True
        )
    }


def earthquake_status():
    """Return a readable live-feed report."""

    try:
        report = fetch_earthquakes()

        lines = [
            "STARCORE — LIVE EARTHQUAKE MONITOR",
            "Source: USGS",
            f"Retrieved: {report['retrieved_utc']}",
            f"Events in feed: {report['event_count']}",
            ""
        ]

        for event in report["events"][:10]:
            lines.append(
                f"M{event['magnitude']} — "
                f"{event['location']}"
            )
            lines.append(
                f"Time: {event['time']} | "
                f"Depth: {event['depth_km']} km"
            )
            lines.append("")

        lines.append(
            "Live observations — not an earthquake prediction."
        )

        return "\n".join(lines)

    except Exception as error:
        return (
            "STARCORE LIVE FEED ERROR\n"
            f"Source: USGS\n"
            f"Details: {error}"
        )

