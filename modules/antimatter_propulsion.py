
import math
from modules.antimatter import calculate_annihilation

C = 299792458


def simulate_propulsion(
    matter_g,
    antimatter_g,
    propellant_kg,
    dry_mass_kg,
    burn_time_s,
    efficiency
):
    if min(matter_g, antimatter_g) < 0:
        raise ValueError("Fuel masses cannot be negative.")

    if propellant_kg <= 0 or dry_mass_kg <= 0:
        raise ValueError("Masses must be greater than zero.")

    if burn_time_s <= 0:
        raise ValueError("Burn time must be positive.")

    if not 0 <= efficiency <= 1:
        raise ValueError("Efficiency must be 0-100%.")

    energy, usable_energy = calculate_annihilation(
        matter_g, antimatter_g, efficiency
    )

    if usable_energy <= 0:
        raise ValueError("No usable propulsion energy.")

    # Energy transferred to propellant kinetic energy
    exhaust_energy = usable_energy

    # Classical exhaust velocity estimate
    exhaust_velocity = math.sqrt(
        2 * exhaust_energy / propellant_kg
    )

    # Flag where relativistic treatment is necessary
    relativistic_warning = exhaust_velocity >= 0.1 * C

    if exhaust_velocity >= C:
        raise ValueError(
            "Classical model invalid: exhaust speed reaches light speed."
        )

    mass_flow = propellant_kg / burn_time_s

    thrust = mass_flow * exhaust_velocity

    initial_mass = dry_mass_kg + propellant_kg

    acceleration = thrust / initial_mass

    delta_v = exhaust_velocity * math.log(
        initial_mass / dry_mass_kg
    )

    return {
        "energy": energy,
        "usable_energy": usable_energy,
        "exhaust_velocity": exhaust_velocity,
        "mass_flow": mass_flow,
        "thrust": thrust,
        "acceleration": acceleration,
        "delta_v": delta_v,
        "relativistic_warning": relativistic_warning
    }


def run_lab():
    print("\nSTARCORE — ANTIMATTER PROPULSION LAB")
    print("=" * 48)
    print("THEORETICAL ENERGY-POWERED ROCKET SIMULATOR")
    print("No real antimatter or propulsion hardware involved.")
    print("-" * 48)

    try:
        matter = float(input("Matter mass (grams): "))
        antimatter = float(input("Antimatter mass (grams): "))
        propellant = float(input("Propellant mass (kg): "))
        dry_mass = float(input("Dry spacecraft mass (kg): "))
        burn_time = float(input("Burn duration (seconds): "))
        efficiency = float(
            input("Energy coupling efficiency (0-100%): ")
        ) / 100

        result = simulate_propulsion(
            matter, antimatter, propellant,
            dry_mass, burn_time, efficiency
        )

        print("\nSTARCORE — PROPULSION RESULTS")
        print("-" * 48)

        print(f"Annihilation energy: {result['energy']:.6e} J")
        print(f"Usable energy: {result['usable_energy']:.6e} J")
        print(
            f"Exhaust velocity: "
            f"{result['exhaust_velocity'] / 1000:.3f} km/s"
        )
        print(f"Mass flow: {result['mass_flow']:.6f} kg/s")
        print(f"Thrust: {result['thrust']:.6f} N")
        print(f"Initial acceleration: {result['acceleration']:.6e} m/s²")
        print(f"Ideal delta-v: {result['delta_v'] / 1000:.3f} km/s")

        if result["relativistic_warning"]:
            print("\nWARNING: Relativistic exhaust treatment is needed.")

        print("\nSCIENTIFIC LIMITATIONS:")
        print("- Assumes all usable energy accelerates propellant.")
        print("- Assumes constant exhaust velocity.")
        print("- Ignores engine mass, shielding and heat losses.")
        print("- Ideal rocket equation; not a flight prediction.")
        print("- Does not model actual antimatter containment.")

    except ValueError as exc:
        print(f"Input error: {exc}")


if __name__ == "__main__":
    run_lab()

