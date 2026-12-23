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


KP_URL = "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"


def fetch_kp():
    records = fetch_noaa(KP_URL)

    if not isinstance(records, list) or not records:
        raise ValueError("NOAA returned an empty or unexpected Kp feed.")

    rows = []
    for item in records:
        if not isinstance(item, dict):
            continue
        try:
            value = float(item.get("kp_index", item.get("Kp")))
            stamp = str(item.get("time_tag", ""))
            if 0 <= value <= 9 and stamp:
                rows.append((stamp, value))
        except (TypeError, ValueError):
            continue

    if not rows:
        raise ValueError("No valid NOAA Kp observations were found.")

    return rows[-1]


def describe_kp(kp):
    if kp >= 9:
        return "G5 - Extreme geomagnetic storm"
    if kp >= 8:
        return "G4 - Severe geomagnetic storm"
    if kp >= 7:
        return "G3 - Strong geomagnetic storm"
    if kp >= 6:
        return "G2 - Moderate geomagnetic storm"
    if kp >= 5:
        return "G1 - Minor geomagnetic storm"
    return "Below NOAA G1 storm threshold"


def assess_aurora(data):
    speed = data["speed_km_s"]
    density = data["density_cm3"]
    bz = data["bz_nt"]
    kp = data["kp_index"]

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

    if kp >= 7:
        score += 2
    elif kp >= 5:
        score += 1

    if score >= 5:
        level = "Elevated aurora-supporting conditions"
    elif score >= 3:
        level = "Moderate aurora-supporting conditions"
    else:
        level = "Low aurora-supporting conditions"

    return {
        "score": score,
        "level": level,
        "kp_activity": describe_kp(kp),
        "note": (
            "Combined solar-wind and planetary Kp indicator "
            "for Scottish Borders awareness. "
            "Not a confirmed local aurora forecast."
        ),
    }


def get_aurora_report():
    data = fetch_solar_wind()
    kp_timestamp, kp = fetch_kp()
    data["kp_index"] = kp
    data["kp_timestamp"] = kp_timestamp

    assessment = assess_aurora(data)

    return {
        "observations": data,
        "assessment": assessment,
        "source": "NOAA Space Weather Prediction Center",
    }
