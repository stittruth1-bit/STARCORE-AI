C = 299792458
JOULES_PER_KWH = 3_600_000


def calculate_annihilation(matter_g, antimatter_g, efficiency=1.0):
    matter = matter_g / 1000
    antimatter = antimatter_g / 1000

    # Equal masses can annihilate in this idealised model.
    reacted_mass = 2 * min(matter, antimatter)

    energy = reacted_mass * C**2
    usable_energy = energy * efficiency

    return energy, usable_energy


def run_lab():
    print("\nSTARCORE — ANTIMATTER RESEARCH LAB")
    print("=" * 45)
    print("THEORETICAL MATTER-ANTIMATTER SIMULATOR")
    print("No real antimatter is produced or handled.")
    print("-" * 45)

    try:
        matter_g = float(input("Matter mass (grams): "))
        antimatter_g = float(input("Antimatter mass (grams): "))
        efficiency = float(input("Energy recovery efficiency (0-100%): ")) / 100

        if matter_g < 0 or antimatter_g < 0:
            raise ValueError("Mass cannot be negative.")

        if not 0 <= efficiency <= 1:
            raise ValueError("Efficiency must be between 0 and 100.")

        energy, usable = calculate_annihilation(
            matter_g, antimatter_g, efficiency
        )

        print("\nSTARCORE — EXPERIMENT RESULTS")
        print("-" * 45)
        print(f"Matter supplied: {matter_g:g} g")
        print(f"Antimatter supplied: {antimatter_g:g} g")
        print(f"Mass that can react: {2 * min(matter_g, antimatter_g):g} g")
        print(f"Theoretical energy: {energy:.6e} joules")
        print(f"Recovered energy: {usable:.6e} joules")
        print(f"Equivalent electrical energy: {usable / JOULES_PER_KWH:.6e} kWh")

        if matter_g != antimatter_g:
            print("\nSome of the larger mass remains unreacted.")

        print("\nSCIENTIFIC NOTES:")
        print("- Assumes complete annihilation of equal masses.")
        print("- Energy recovery is an idealised estimate.")
        print("- Real annihilation produces multiple particles.")
        print("- Antimatter production consumes far more energy")
        print("  than we can currently recover from it.")
        print("- This is a physics simulation, not an engine design.")

    except ValueError as exc:
        print(f"Input error: {exc}")


if __name__ == "__main__":
    run_lab()
