import requests
from datetime import date, datetime, timedelta
from statistics import mean
from math import isfinite

API = "https://archive-api.open-meteo.com/v1/archive"

STATIONS = {
    "Vostok": (-78.46, 106.84, 3488),
    "South Pole": (-90.00, 0.00, 2835),
    "McMurdo": (-77.85, 166.67, 10),
}

BASELINE_START = "1991-01-01"
BASELINE_END = "2020-12-31"


def fetch_daily(lat, lon, elevation, start, end):
    params = {
        "latitude": lat,
        "longitude": lon,
        "elevation": elevation,
        "start_date": start,
        "end_date": end,
        "daily": "temperature_2m_mean",
        "timezone": "GMT",
        "models": "era5",
    }

    response = requests.get(API, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    temps = daily.get("temperature_2m_mean", [])

    return [
        (date.fromisoformat(day), float(temp))
        for day, temp in zip(dates, temps)
        if temp is not None and isfinite(float(temp))
    ]


def latest_available_day(lat, lon, elevation):
    today = date.today()
    end = today - timedelta(days=1)
    start = end - timedelta(days=20)

    records = fetch_daily(
        lat, lon, elevation,
        start.isoformat(), end.isoformat()
    )

    if not records:
        raise RuntimeError("No recent ERA5 data returned")

    return max(records, key=lambda item: item[0])


def seasonal_baseline(lat, lon, elevation, target_date):
    records = fetch_daily(
        lat, lon, elevation,
        BASELINE_START, BASELINE_END
    )

    annual_means = []

    for year in range(1991, 2021):
        try:
            centre = date(year, target_date.month, target_date.day)
        except ValueError:
            continue

        window_values = [
            temp for day, temp in records
            if day.year == year
            and abs((day - centre).days) <= 7
        ]

        if window_values:
            annual_means.append(mean(window_values))

    if len(annual_means) < 20:
        raise RuntimeError(
            f"Insufficient baseline years: {len(annual_means)}"
        )

    return mean(annual_means), len(annual_means)


def classify_anomaly(anomaly):
    if anomaly >= 10:
        return "VERY WARM DAILY DEPARTURE"
    if anomaly >= 5:
        return "WARM DAILY DEPARTURE"
    if anomaly <= -10:
        return "VERY COLD DAILY DEPARTURE"
    if anomaly <= -5:
        return "COLD DAILY DEPARTURE"
    return "WITHIN 5 C OF SEASONAL BASELINE"


def run_polar_anomaly():
    print("\nSTARCORE — POLAR ANOMALY DETECTOR")
    print("Reference: ERA5 reanalysis, 1991–2020")
    print("Comparing latest available day with a 15-day seasonal window")
    print("-" * 48)

    for name, (lat, lon, elevation) in STATIONS.items():
        print(f"\nChecking {name}...")

        try:
            recent_date, recent_temp = latest_available_day(
                lat, lon, elevation
            )

            baseline, years = seasonal_baseline(
                lat, lon, elevation, recent_date
            )

            anomaly = recent_temp - baseline

            print(f"Date: {recent_date.isoformat()}")
            print(f"Daily mean: {recent_temp:.1f} C")
            print(f"Seasonal baseline: {baseline:.1f} C")
            print(f"Departure: {anomaly:+.1f} C")
            print(f"Baseline years: {years}")
            print(f"Assessment: {classify_anomaly(anomaly)}")

        except Exception as error:
            print(f"DATA ERROR: {error}")

    print("\n" + "-" * 48)
    print("Scientific note:")
    print("A daily departure is not proof of long-term climate change.")
    print("ERA5 is reanalysis data, not a direct station observation.")
    print("Use multi-year trends and satellite data for climate conclusions.")
    print("Source: Open-Meteo Historical Weather API / ERA5")


if __name__ == "__main__":
    run_polar_anomaly()
