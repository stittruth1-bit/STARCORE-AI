"""STARCORE asteroid impact scenario model.

This module calculates kinetic energy only.
It does not predict a real impact, blast radius,
crater size, tsunami, or evacuation zone.
"""

from dataclasses import dataclass, asdict
from math import pi
from typing import Optional


JOULES_PER_MEGATON_TNT = 4.184e15


@dataclass
class ImpactScenario:
    diameter_m: float
    density_kg_m3: float
    velocity_m_s: float
    impact_angle_deg: float
    location_type: str
    population_in_modelled_hazard_zone: Optional[int] = None

    def validate(self):
        if self.diameter_m <= 0:
            raise ValueError("Diameter must be greater than zero")

        if self.density_kg_m3 <= 0:
            raise ValueError("Density must be greater than zero")

        if self.velocity_m_s <= 0:
            raise ValueError("Velocity must be greater than zero")

        if not 0 < self.impact_angle_deg <= 90:
            raise ValueError("Impact angle must be above 0 and at most 90 degrees")

        if self.location_type not in {"land", "ocean"}:
            raise ValueError("Location type must be land or ocean")

        population = self.population_in_modelled_hazard_zone
        if population is not None and population < 0:
            raise ValueError("Population cannot be negative")

    def calculate(self):
        self.validate()

        radius_m = self.diameter_m / 2

        # Spherical-body mass approximation
        volume_m3 = (4 / 3) * pi * radius_m ** 3
        mass_kg = volume_m3 * self.density_kg_m3

        # Classical kinetic energy: E = 1/2 m v^2
        energy_joules = 0.5 * mass_kg * self.velocity_m_s ** 2
        energy_megatons = energy_joules / JOULES_PER_MEGATON_TNT

        return {
            "model": "STARCORE Impact Scenario",
            "scenario_type": "hypothetical",
            "impact_location": self.location_type,
            "asteroid": {
                "diameter_m": self.diameter_m,
                "density_kg_m3": self.density_kg_m3,
                "velocity_m_s": self.velocity_m_s,
                "impact_angle_deg": self.impact_angle_deg,
                "estimated_mass_kg": mass_kg,
            },
            "impact_energy": {
                "joules": energy_joules,
                "megatons_tnt_equivalent": energy_megatons,
            },
            "population_in_modelled_hazard_zone":
                self.population_in_modelled_hazard_zone,
            "limitations": [
                "Energy estimate only; not a real impact forecast.",
                "No blast, thermal, crater, seismic, or ejecta model.",
                "No tsunami or coastal inundation model.",
                "Population must come from a validated hazard map.",
                "No evacuation target is inferred from energy alone.",
            ],
        }


if __name__ == "__main__":
    # Illustrative test inputs only - not a tracked asteroid.
    for impact_type in ("land", "ocean"):
        scenario = ImpactScenario(
            diameter_m=100,
            density_kg_m3=3000,
            velocity_m_s=20000,
            impact_angle_deg=45,
            location_type=impact_type,
        )

        print(f"\n--- {impact_type.upper()} TEST SCENARIO ---")
        report = scenario.calculate()

        print(
            "Energy (megatons TNT):",
            round(
                report["impact_energy"]["megatons_tnt_equivalent"],
                3,
            ),
        )
        print("Scenario status:", report["scenario_type"])
        print("Limitations:", len(report["limitations"]))
