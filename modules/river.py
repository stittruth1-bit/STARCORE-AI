import json
from urllib.request import urlopen, Request
from urllib.parse import urlencode

BASE_URL = "https://timeseries.sepa.org.uk/KiWIS/KiWIS"

def get_river_data():
    params = {
        "service": "kisters",
        "type": "queryServices",
        "datasource": "0",
        "request": "getTimeseriesValues",
        "ts_path": "1/14985/SG/15m.Cmd",
        "period": "P1D",
        "returnfields": "Timestamp,Value,Quality Code",
        "format": "json"
    }

    url = BASE_URL + "?" + urlencode(params)
    request = Request(url, headers={
        "User-Agent": "STARCORE-ATLAS/1.0"
    })

    with urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result or not result[0].get("data"):
        raise ValueError("No river readings returned")

    return result[0]["data"]


def river_status():
    try:
        readings = get_river_data()
        valid = [
            row for row in readings
            if len(row) >= 3 and row[1] is not None
        ]

        if not valid:
            return "No valid river readings available."

        latest = valid[-1]
        first = valid[0]
        values = [float(row[1]) for row in valid]

        change = float(latest[1]) - float(first[1])

        if change < -0.005:
            trend = "FALLING"
        elif change > 0.005:
            trend = "RISING"
        else:
            trend = "STEADY"

        return "\n".join([
            "STARCORE - SEPA RIVER MONITOR",
            "Station: Philiphaugh, near Selkirk",
            "Station ID: 14985",
            "Source: SEPA",
            "",
            f"Latest reading: {latest[1]}",
            f"Timestamp: {latest[0]}",
            f"First reading: {first[1]}",
            f"Change: {change:+.3f}",
            f"Trend: {trend}",
            f"Readings received: {len(valid)}",
            f"Lowest reading: {min(values):.3f}",
            f"Highest reading: {max(values):.3f}",
            "",
            "Gauge trend only; not a flood prediction.",
            "Check official SEPA flood warnings."
        ])

    except Exception as error:
        return f"SEPA RIVER ERROR: {error}"
