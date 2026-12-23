import json
import ssl
import certifi
from urllib.request import urlopen

WIND_URL = (
    "https://services.swpc.noaa.gov/json/rtsw/"
    "rtsw_wind_1m.json"
)

MAG_URL = (
    "https://services.swpc.noaa.gov/json/rtsw/"
    "rtsw_mag_1m.json"
)


def fetch_noaa(url):
    context = ssl.create_default_context(cafile=certifi.where())

    with urlopen(url, timeout=20, context=context) as response:
        return json.loads(response.read().decode("utf-8"))


def latest_observation(url, required_fields):
    records = fetch_noaa(url)

    if not isinstance(records, list):
        raise ValueError("Unexpected NOAA response format")

    valid_records = []

    for record in records:
        if not isinstance(record, dict):
            continue

        if record.get("active") is not True:
            continue

        timestamp = record.get("time_tag")

        if not timestamp:
            continue

        try:
            values = {
                field: float(record[field])
                for field in required_fields
            }
        except (KeyError, TypeError, ValueError):
            continue

        values["timestamp"] = timestamp
        values["source"] = record.get("source", "Unknown")
        valid_records.append(values)

    if not valid_records:
        raise ValueError("No active valid NOAA observations found")

    return max(
        valid_records,
        key=lambda item: item["timestamp"]
    )


def fetch_solar_wind():
    wind = latest_observation(
        WIND_URL,
        ["proton_speed", "proton_density"]
    )

    magnetic = latest_observation(
        MAG_URL,
        ["bz_gsm"]
    )

    return {
        "speed_km_s": wind["proton_speed"],
        "density_cm3": wind["proton_density"],
        "bz_nt": magnetic["bz_gsm"],
        "plasma_timestamp": wind["timestamp"],
        "magnetic_timestamp": magnetic["timestamp"],
        "plasma_source": wind["source"],
        "magnetic_source": magnetic["source"],
    }


def assess_aurora(data):
    speed = data["speed_km_s"]
    density = data["density_cm3"]
    bz = data["bz_nt"]

    score = 0

    if speed >= 500:
        score += 2
    elif speed >= 400:
        score += 1

    if density >= 10:
        score += 1

    if bz <= -10:
        score += 3
    elif bz <= -5:
        score += 2
    elif bz < 0:
        score += 1

    if score >= 5:
        level = "Elevated solar-wind conditions"
    elif score >= 3:
        level = "Moderate solar-wind activity"
    else:
        level = "Low solar-wind activity"

    return {
        "score": score,
        "level": level,
        "note": (
            "Solar-wind indicator only. "
            "Not a confirmed local aurora forecast."
        ),
    }


def get_aurora_report():
    data = fetch_solar_wind()
    assessment = assess_aurora(data)

    return {
        "observations": data,
        "assessment": assessment,
        "source": "NOAA Space Weather Prediction Center",
    }
