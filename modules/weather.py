from datetime import datetime, timedelta, timezone
from urllib.request import urlopen, Request
from urllib.parse import urlencode
import json

LAT = 55.55
LON = -2.84

def get_nasa_data():
    end = datetime.now(timezone.utc).date() - timedelta(days=3)
    start = end - timedelta(days=6)

    params = {
        "parameters": "T2M,RH2M,PRECTOTCORR,WS10M",
        "community": "AG",
        "longitude": LON,
        "latitude": LAT,
        "start": start.strftime("%Y%m%d"),
        "end": end.strftime("%Y%m%d"),
        "format": "JSON"
    }

    url = (
        "https://power.larc.nasa.gov/api/temporal/daily/point?"
        + urlencode(params)
    )

    request = Request(
        url,
        headers={"User-Agent": "STARCORE-ATLAS/1.0"}
    )

    with urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))

    return data["properties"]["parameter"]


def nasa_weather():
    try:
        weather = get_nasa_data()

        output = [
            "NASA POWER - ATLAS WEATHER INTELLIGENCE",
            "Location: Approximate Selkirk coordinates",
            "Source: NASA POWER",
            "Daily observations (not a live forecast)",
            ""
        ]

        for date in sorted(weather["T2M"]):
            output.append(
                f"{date}: {weather['T2M'][date]} C | "
                f"Humidity: {weather['RH2M'][date]}% | "
                f"Rain: {weather['PRECTOTCORR'][date]} mm | "
                f"Wind: {weather['WS10M'][date]} m/s"
            )

        return "\n".join(output)

    except Exception as error:
        return f"NASA WEATHER ERROR: {error}"


def rainfall_monitor():
    try:
        weather = get_nasa_data()
        rainfall = weather["PRECTOTCORR"]

        valid = {
            date: float(value)
            for date, value in rainfall.items()
            if value is not None and float(value) >= 0
        }

        if not valid:
            return "No valid NASA rainfall observations available."

        total = sum(valid.values())
        highest_date = max(valid, key=valid.get)
        highest = valid[highest_date]

        output = [
            "ATLAS RAINFALL MONITOR",
            "Location: Approximate Selkirk coordinates",
            "Source: NASA POWER",
            "",
            f"Seven-day rainfall total: {total:.2f} mm",
            f"Highest daily rainfall: {highest:.2f} mm",
            f"Date: {highest_date}",
            "",
            "DAILY RAINFALL INDICATORS"
        ]

        for date, amount in sorted(valid.items()):
            if amount >= 30:
                level = "VERY HEAVY RAINFALL INDICATOR"
            elif amount >= 15:
                level = "HEAVY RAINFALL INDICATOR"
            else:
                level = "No high-rainfall threshold reached"

            output.append(f"{date}: {amount:.2f} mm - {level}")

        output.extend([
            "",
            "MONITORING STATUS:",
            "These are experimental rainfall thresholds.",
            "They are NOT official flood warnings or predictions.",
            "Check SEPA for current Scottish flood alerts."
        ])

        return "\n".join(output)

    except Exception as error:
        return f"ATLAS RAINFALL ERROR: {error}"
