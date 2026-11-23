import requests
from datetime import datetime, timezone

FEED_URL = (
    "https://earthquake.usgs.gov/earthquakes/feed/v1.0/"
    "summary/2.5_week.geojson"
)

# Approximate monitoring zones around the Pacific Ring of Fire.
# Format: name, minimum longitude, maximum longitude,
#         minimum latitude, maximum latitude.
ZONES = [
    ("Alaska and Aleutians", -180, -130, 50, 72),
    ("North America Pacific", -130, -105, 5, 60),
    ("Central America", -110, -75, -5, 25),
    ("South America Andes", -82, -65, -56, 12),
    ("Japan and Kurils", 140, 170, 30, 65),
    ("Philippines", 120, 130, 0, 25),
    ("Indonesia", 95, 140, -12, 10),
    ("Tonga and Kermadec", 165, 180, -50, -10),
    ("Tonga and Kermadec", -180, -170, -50, -10),
    ("New Zealand", 165, 180, -48, -33),
]


def find_zone(longitude, latitude):
    for name, west, east, south, north in ZONES:
        if west <= longitude <= east and south <= latitude <= north:
            return name
    return None


def run_ring_of_fire():
    print("\nSTARCORE — RING OF FIRE EARTHQUAKE MONITOR")
    print("Source: US Geological Survey (USGS)")
    print("Feed: Magnitude 2.5+ earthquakes, past 7 days")
    print("-" * 52)
    print("Connecting to USGS live earthquake feed...\n")

    try:
        response = requests.get(FEED_URL, timeout=25)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        print(f"USGS connection error: {exc}")
        return
    except ValueError:
        print("USGS returned data that could not be read.")
        return

    events = []

    for feature in data.get("features", []):
        props = feature.get("properties") or {}
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates") or []

        if len(coords) < 3:
            continue

        longitude, latitude, depth = coords[:3]
        zone = find_zone(longitude, latitude)

        if zone is None:
            continue

        magnitude = props.get("mag")
        if magnitude is None:
            continue

        events.append({
            "magnitude": float(magnitude),
            "place": props.get("place") or "Unknown location",
            "time": props.get("time"),
            "depth": depth,
            "zone": zone,
            "url": props.get("url") or "",
        })

    events.sort(key=lambda event: event["time"] or 0, reverse=True)

    print(f"USGS feed events: {len(data.get('features', []))}")
    print(f"Events inside monitoring zones: {len(events)}")
    print("-" * 52)

    if not events:
        print("No matching earthquakes found in this feed.")
        print("This does not mean the region has no seismic activity.")
        return

    for event in events[:30]:
        timestamp = event["time"]
        if timestamp:
            event_time = datetime.fromtimestamp(
                timestamp / 1000, tz=timezone.utc
            ).strftime("%Y-%m-%d %H:%M UTC")
        else:
            event_time = "Time unavailable"

        mag = event["magnitude"]

        if mag >= 7.0:
            level = "MAJOR"
        elif mag >= 6.0:
            level = "STRONG"
        elif mag >= 4.5:
            level = "NOTABLE"
        else:
            level = "MONITOR"

        print(f"\nM{mag:.1f} — {level}")
        print(f"Region: {event['zone']}")
        print(f"Location: {event['place']}")
        print(f"Depth: {event['depth']:.1f} km")
        print(f"Time: {event_time}")

        if event["url"]:
            print(f"USGS: {event['url']}")

    print("\n" + "-" * 52)
    print("SCIENTIFIC NOTES:")
    print("- This is an earthquake activity monitor, not a predictor.")
    print("- Monitoring zones are approximate geographic filters.")
    print("- Magnitude and depth estimates can be revised by USGS.")
    print("- The feed may omit smaller earthquakes below M2.5.")
    print("Source: USGS Earthquake Hazards Program")
