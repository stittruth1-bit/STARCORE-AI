
"""
STARCORE Electric Aircraft
Battery and flight-range estimation.

This is an educational simulation, not a flight-planning
or aircraft-certification tool.
"""


def estimate_flight(
    battery_kwh=120.0,
    reserve_percent=15.0,
    cruise_power_kw=75.0,
    cruise_speed_kmh=220.0,
):
    """Estimate endurance and range from battery energy."""

    values = (
        battery_kwh,
        reserve_percent,
        cruise_power_kw,
        cruise_speed_kmh,
    )

    if any(value <= 0 for value in values):
        raise ValueError("All inputs must be positive.")

    if reserve_percent >= 100:
        raise ValueError("Reserve must be below 100%.")

    usable_energy = battery_kwh * (
        1 - reserve_percent / 100
    )

    endurance_hours = usable_energy / cruise_power_kw
    estimated_range = endurance_hours * cruise_speed_kmh

    return {
        "battery_kwh": battery_kwh,
        "usable_energy_kwh": usable_energy,
        "endurance_hours": endurance_hours,
        "estimated_range_km": estimated_range,
    }


def report():
    result = estimate_flight()

    print("\nSTARCORE — ELECTRIC AIRCRAFT")
    print("----------------------------")
    print(f"Battery: {result['battery_kwh']:.1f} kWh")
    print(
        "Usable energy: "
        f"{result['usable_energy_kwh']:.1f} kWh"
    )
    print(
        "Estimated endurance: "
        f"{result['endurance_hours']:.2f} hours"
    )
    print(
        "Theoretical range: "
        f"{result['estimated_range_km']:.1f} km"
    )
    print("\nSIMULATION ONLY — NOT FLIGHT CERTIFIED")


if __name__ == "__main__":
    report()

