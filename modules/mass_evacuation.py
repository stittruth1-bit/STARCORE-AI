
"""
STARCORE MASS EVACUATION SYSTEM
Version 1.0
Purpose: Large-scale disaster evacuation modelling.
"""

from dataclasses import dataclass, asdict
try:
    from .evacuation_config import EVACUATION_RATE
except ImportError:
    from evacuation_config import EVACUATION_RATE


@dataclass
class EvacuationScenario:
    population: int = 8_000_000_000
    warning_months: int = 6
    evacuation_target: float = EVACUATION_RATE
    shelter_capacity: int = 100_000_000
    transport_per_day: int = 5_000_000
    water_litres_per_person: float = 15.0
    food_kg_per_person: float = 0.75


class MassEvacuation:

    def __init__(self, scenario=None):
        self.scenario = scenario or EvacuationScenario()
        self.validate()

    def validate(self):
        s = self.scenario

        if s.population <= 0:
            raise ValueError("Population must be positive")

        if s.warning_months <= 0:
            raise ValueError("Warning period must be positive")

        if not 0 < s.evacuation_target <= 1:
            raise ValueError("Target must be between 0 and 1")

        if s.shelter_capacity < 0 or s.transport_per_day < 0:
            raise ValueError("Capacity cannot be negative")

        if s.water_litres_per_person < 0 or s.food_kg_per_person < 0:
            raise ValueError("Supply requirements cannot be negative")

    def population_model(self):
        s = self.scenario
        target = int(s.population * s.evacuation_target)

        return {
            "total_population": s.population,
            "evacuation_target": target,
            "population_not_targeted": s.population - target
        }

    def timeline_model(self):
        s = self.scenario
        days = s.warning_months * 30
        target = int(s.population * s.evacuation_target)

        available = s.transport_per_day * days

        return {
            "warning_days": days,
            "required_people_per_day": (target + days - 1) // days,
            "available_transport_capacity": available,
            "transport_shortfall": max(0, target - available),
            "transport_feasible": available >= target
        }

    def shelter_model(self):
        s = self.scenario
        target = int(s.population * s.evacuation_target)

        return {
            "required_shelter_places": target,
            "available_shelter_places": s.shelter_capacity,
            "shelter_shortfall": max(
                0, target - s.shelter_capacity
            ),
            "coverage_percent": round(
                min(100, s.shelter_capacity / target * 100), 2
            )
        }

    def humanitarian_supplies(self):
        s = self.scenario
        people = int(s.population * s.evacuation_target)
        days = s.warning_months * 30

        return {
            "water_litres_per_day":
                people * s.water_litres_per_person,

            "water_total_litres":
                people * s.water_litres_per_person * days,

            "food_kg_per_day":
                people * s.food_kg_per_person,

            "food_total_kg":
                people * s.food_kg_per_person * days
        }

    def full_report(self):
        return {
            "system": "STARCORE MASS EVACUATION",
            "scenario": asdict(self.scenario),
            "population": self.population_model(),
            "timeline": self.timeline_model(),
            "shelters": self.shelter_model(),
            "supplies": self.humanitarian_supplies()
        }


def run_mass_evacuation():

    system = MassEvacuation()
    report = system.full_report()

    print("\n======================================")
    print(" STARCORE MASS EVACUATION SYSTEM")
    print("======================================")

    for section, data in report.items():
        print(f"\n{section.upper()}")

        if isinstance(data, dict):
            for key, value in data.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {data}")

    print("\nEVACUATION ANALYSIS COMPLETE")
    return report


if __name__ == "__main__":
    run_mass_evacuation()

