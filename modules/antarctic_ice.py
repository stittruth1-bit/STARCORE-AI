import csv
import io
import requests
from datetime import date
from statistics import mean

BASE = (
    "https://noaadata.apps.nsidc.org/NOAA/G02135/"
    "south/daily/data/"
)

DAILY_URL = BASE + "S_seaice_extent_daily_v4.0.csv"
CLIMATE_URL = (
    BASE + "S_seaice_extent_climatology_1981-2010_v4.0.csv"
)


def download_csv(url):
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    return list(csv.reader(io.StringIO(response.text)))


def load_latest_extent():
    rows = download_csv(DAILY_URL)
    readings = []

    # NSIDC files contain two header rows.
    for row in rows[2:]:
        try:
            year = int(row[0])
            month = int(row[1])
            day = int(row[2])
            extent = float(row[3])

            if extent >= 0:
                readings.append(
                    (date(year, month, day), extent)
                )
        except (ValueError, IndexError):
            continue

    if not readings:
        raise RuntimeError("No valid Antarctic extent data found")

    readings.sort(key=lambda item: item[0])
    return readings[-1], readings


def load_climatology():
    rows = download_csv(CLIMATE_URL)
    climate = {}

    # Columns: DOY, average, standard deviation,
    # 10th, 25th, 50th, 75th, 90th percentiles.
    for row in rows[2:]:
        try:
            doy = int(row[0])
            climate[doy] = {
                "average": float(row[1]),
                "std": float(row[2]),
                "p10": float(row[3]),
                "p50": float(row[5]),
                "p90": float(row[7]),
            }
        except (ValueError, IndexError):
            continue

    return climate


def climatology_day(day):
    doy = day.timetuple().tm_yday

    # NSIDC climatology includes leap day in its 366-day calendar.
    leap_year = (
        day.year % 4 == 0
        and (day.year % 100 != 0 or day.year % 400 == 0)
    )

    if not leap_year and day.month > 2:
        doy += 1

    return doy


def run_antarctic_ice():
    print("\nSTARCORE — ANTARCTIC SEA-ICE MONITOR")
    print("Satellite dataset: NSIDC Sea Ice Index v4.0")
    print("Historical reference: 1981–2010")
    print("-" * 48)

    try:
        (latest_date, extent), readings = load_latest_extent()
        climate = load_climatology()

        doy = climatology_day(latest_date)

        if doy not in climate:
            raise RuntimeError("No matching climatology day found")

        baseline = climate[doy]
        anomaly = extent - baseline["average"]
        percent = (
            anomaly / baseline["average"] * 100
            if baseline["average"] else 0
        )

        recent = [
            value for day, value in readings
            if 0 <= (latest_date - day).days <= 4
        ]

        print(f"Latest data date: {latest_date}")
        print(f"Sea-ice extent: {extent:.3f} million km2")
        print(
            "1981–2010 daily average: "
            f"{baseline['average']:.3f} million km2"
        )
        print(
            f"Departure: {anomaly:+.3f} million km2"
        )
        print(f"Percentage departure: {percent:+.1f}%")
        print(
            "Historical 10th–90th range: "
            f"{baseline['p10']:.3f} to "
            f"{baseline['p90']:.3f} million km2"
        )

        if extent < baseline["p10"]:
            assessment = "BELOW HISTORICAL 10TH PERCENTILE"
        elif extent > baseline["p90"]:
            assessment = "ABOVE HISTORICAL 90TH PERCENTILE"
        else:
            assessment = "WITHIN HISTORICAL 10TH–90TH RANGE"

        print(f"Assessment: {assessment}")

        if len(recent) == 5:
            print(
                "Five-day mean extent: "
                f"{mean(recent):.3f} million km2"
            )

        print("\nScientific notes:")
        print("- Extent is not the same as ice-covered area.")
        print("- This measures floating Antarctic sea ice.")
        print("- It does not measure land ice-sheet mass.")
        print("- A daily anomaly is not a long-term climate trend.")
        print("- Recent satellite values may be revised.")

        print("\nSource: NSIDC Sea Ice Index, Version 4.0")
        print("Data: NOAA@NSIDC satellite-derived observations")

    except Exception as error:
        print(f"ANTARCTIC ICE DATA ERROR: {error}")


if __name__ == "__main__":
    run_antarctic_ice()
