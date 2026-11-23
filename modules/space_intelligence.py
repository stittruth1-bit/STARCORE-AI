import json
import urllib.request
from datetime import datetime, timezone

ISS_URL = (
    "https://celestrak.org/NORAD/elements/"
    "gp.php?CATNR=25544&FORMAT=json"
)


def get_iss_data():
    request = urllib.request.Request(
        ISS_URL,
        headers={"User-Agent": "STARCORE-AZALEA/1.0"}
    )

    try:
        with urllib.request.urlopen(
            request, timeout=20
        ) as response:
            if response.status != 200:
                return "Satellite data service unavailable."

            data = json.loads(response.read().decode())

        if not data:
            return "No satellite records returned."

        satellite = data[0]

        required = [
            "OBJECT_NAME",
            "NORAD_CAT_ID",
            "EPOCH",
            "INCLINATION",
            "ECCENTRICITY",
            "MEAN_MOTION"
        ]

        if not all(key in satellite for key in required):
            return "Satellite record failed validation."

        retrieved = datetime.now(timezone.utc).isoformat()

        return (
            "STARCORE AZALEA - SATELLITE INTELLIGENCE\n"
            "----------------------------------------\n"
            f"Satellite: {satellite['OBJECT_NAME']}\n"
            f"NORAD ID: {satellite['NORAD_CAT_ID']}\n"
            f"Orbital epoch: {satellite['EPOCH']}\n"
            f"Inclination: {satellite['INCLINATION']} degrees\n"
            f"Eccentricity: {satellite['ECCENTRICITY']}\n"
            f"Mean motion: {satellite['MEAN_MOTION']} rev/day\n"
            f"Retrieved: {retrieved}\n"
            "Source: CelesTrak\n"
            "Status: Orbital elements retrieved\n"
            "Note: Not a live position or collision prediction."
        )

    except Exception as error:
        return f"AZALEA CONNECTION ERROR: {error}"
