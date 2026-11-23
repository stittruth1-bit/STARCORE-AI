
"""
STARCORE REGIONAL EVACUATION ENGINE
Version 2.0
Illustrative planning model — not a real-world forecast.
"""

from dataclasses import dataclass
try:
    from .evacuation_config import EVACUATION_RATE
except ImportError:
    from evacuation_config import EVACUATION_RATE


@dataclass
class Region:
    name: str
    population: int
    evacuation_rate: float
    transport_per_day: int
    shelter_capacity: int


REGIONS = [
    Region("Africa", 1_500_000_000, EVACUATION_RATE, 2_000_000, 100_000_000),
    Region("Asia", 4_800_000_000, EVACUATION_RATE, 5_000_000, 300_000_000),
    Region("Europe", 750_000_000, EVACUATION_RATE, 2_000_000, 100_000_000),
    Region("North America", 620_000_000, EVACUATION_RATE, 2_000_000, 100_000_000),
    Region("South America", 440_000_000, EVACUATION_RATE, 1_000_000, 50_000_000),
    Region("Oceania", 50_000_000, EVACUATION_RATE, 500_000, 10_000_000),
]

WARNING_DAYS = 180
WATER_PER_PERSON = 15
FOOD_PER_PERSON = 0.75


def analyse_region(region):
    target = int(region.population * region.evacuation_rate)

    transport_capacity = (
        region.transport_per_day * WARNING_DAYS
    )

    people_transportable = min(target, transport_capacity)

    water_daily = target * WATER_PER_PERSON
    food_daily = target * FOOD_PER_PERSON

    return {
        "population": region.population,
        "evacuation_target": target,
        "transport_capacity": transport_capacity,
        "transport_shortfall": max(
            0, target - transport_capacity
        ),
        "shelter_capacity": region.shelter_capacity,
        "shelter_shortfall": max(
            0, target - region.shelter_capacity
        ),
        "people_transportable": people_transportable,
        "water_litres_daily": water_daily,
        "food_kg_daily": food_daily,
        "water_total_litres": water_daily * WARNING_DAYS,
        "food_total_kg": food_daily * WARNING_DAYS,
    }


def run_regional_analysis():
    print("\n====================================")
    print(" STARCORE REGIONAL EVACUATION 2.0")
    print("====================================")
    print(f"Warning period: {WARNING_DAYS} days")

    total_population = 0
    total_target = 0

    for region in REGIONS:
        report = analyse_region(region)

        total_population += report["population"]
        total_target += report["evacuation_target"]

        print(f"\n--- {region.name.upper()} ---")

        for key, value in report.items():
            print(f"{key}: {value:,}")

    print("\n====================================")
    print("GLOBAL SUMMARY")
    print("====================================")
    print(f"Population: {total_population:,}")
    print(f"Evacuation target: {total_target:,}")
    print(f"Regions analysed: {len(REGIONS)}")
    print("\nREGIONAL ANALYSIS COMPLETE")


if __name__ == "__main__":
    run_regional_analysis()

