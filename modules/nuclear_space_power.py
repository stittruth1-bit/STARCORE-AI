from dataclasses import dataclass
import math


@dataclass
class NuclearPowerSystem:
    isotope: str = "Carbon-14"
    initial_power_w: float = 0.000001
    spacecraft_load_w: float = 0.0000005
    mission_years: float = 10.0
    half_life_years: float = 5730.0

    def estimated_output(self):
        return self.initial_power_w * math.pow(
            0.5, self.mission_years / self.half_life_years
        )

    def power_margin(self):
        return self.estimated_output() - self.spacecraft_load_w

    def status(self):
        output = self.estimated_output()
        margin = self.power_margin()

        if margin > 0:
            condition = "POWER SUFFICIENT"
        elif margin == 0:
            condition = "POWER BALANCED"
        else:
            condition = "POWER DEFICIT"

        return (
            "STARCORE — NUCLEAR SPACE POWER\n"
            f"Technology: {self.isotope}\n"
            f"Mission duration: {self.mission_years:.1f} years\n"
            f"Initial output: {self.initial_power_w:.9e} W "
            f"({self.initial_power_w * 1e6:.6f} µW)\n"
            f"Estimated output: {output:.9e} W "
            f"({output * 1e6:.6f} µW)\n"
            f"Spacecraft load: {self.spacecraft_load_w:.9e} W "
            f"({self.spacecraft_load_w * 1e6:.6f} µW)\n"
            f"Power margin: {margin:.9e} W "
            f"({margin * 1e6:.6f} µW)\n"
            f"System status: {condition}\n"
            "NOTE: Illustrative engineering model only."
        )


def nuclear_space_power(arguments=""):
    system = NuclearPowerSystem()

    try:
        values = arguments.split()

        if len(values) > 2:
            return "Usage: /nuclearpower [mission_years] [load_micro_w]"

        if values:
            system.mission_years = float(values[0])

        if len(values) == 2:
            system.spacecraft_load_w = float(values[1]) / 1_000_000

        if system.mission_years < 0:
            return "ERROR: Mission duration cannot be negative."

        if system.spacecraft_load_w < 0:
            return "ERROR: Spacecraft load cannot be negative."

    except ValueError:
        return "ERROR: Enter numeric values. Example: /nuclearpower 25 0.7"

    
    return system.status()
