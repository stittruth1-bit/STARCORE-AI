
"""
STARCORE — MARS RESEARCH LABORATORY
Version 1.0
Offline educational module
Standard library only.
"""

MODULE_NAME = "STARCORE Mars Research Laboratory"

MARS_FACTS = {
    "Planet": "Mars",
    "Planet type": "Terrestrial rocky planet",
    "Mean solar distance": "228 million km",
    "Mean radius": "3,390 km",
    "Surface gravity": "3.71 m/s²",
    "Atmosphere": "Mostly carbon dioxide",
    "Mean temperature": "-63 Celsius",
    "Day length": "24 hours 39 minutes",
    "Year length": "687 Earth days",
    "Moons": "Phobos and Deimos",
    "Polar ice": "Water ice and seasonal CO2 frost"
}


def mars_weight(earth_weight):
    """Calculate equivalent scale reading on Mars."""
    if earth_weight < 0:
        raise ValueError("Weight cannot be negative.")
    return earth_weight * (3.71 / 9.80665)


def mars_travel_time(distance_km, speed_km_s):
    """Simplified constant-speed travel calculator."""
    if distance_km < 0 or speed_km_s <= 0:
        raise ValueError("Invalid distance or speed.")

    seconds = distance_km / speed_km_s
    return seconds / 86400


def oxygen_requirement(crew, days):
    """Educational oxygen volume estimate in litres."""
    if crew < 1 or days < 0:
        raise ValueError("Invalid crew or duration.")

    litres_per_person_day = 550
    return crew * days * litres_per_person_day


def solar_power(area, efficiency, dust_factor=0.75):
    """Simplified Mars solar panel output estimate."""
    if area < 0:
        raise ValueError("Area cannot be negative.")

    if not 0 <= efficiency <= 1:
        raise ValueError("Efficiency must be between 0 and 1.")

    if not 0 <= dust_factor <= 1:
        raise ValueError("Dust factor must be between 0 and 1.")

    mars_solar_irradiance = 590

    return (
        area
        * efficiency
        * mars_solar_irradiance
        * dust_factor
    )


def impact_energy(mass, velocity_km_s):
    """Calculate hypothetical impact kinetic energy."""
    if mass < 0 or velocity_km_s < 0:
        raise ValueError("Invalid input.")

    velocity = velocity_km_s * 1000
    return 0.5 * mass * velocity ** 2


def mars_research():
    print("\n" + "=" * 45)
    print("STARCORE MARS RESEARCH LABORATORY")
    print("=" * 45)

    for key, value in MARS_FACTS.items():
        print(f"{key}: {value}")

    print("\nRESEARCH OBJECTIVES")
    print("- Explore Martian geology.")
    print("- Investigate water and polar ice.")
    print("- Study the Martian atmosphere.")
    print("- Develop future habitat concepts.")
    print("- Investigate robotic exploration.")
    print("- Study radiation protection.")

    print("\nAll simulations are educational estimates.")
    print("They are not operational mission-control systems.")


QUIZ = [
    (
        "What is the main gas in Mars' atmosphere?",
        ["Oxygen", "Carbon dioxide", "Hydrogen", "Helium"],
        2
    ),
    (
        "What is Mars' approximate surface gravity?",
        ["3.71 m/s2", "9.81 m/s2", "15 m/s2", "1.62 m/s2"],
        1
    ),
    (
        "What are the two moons of Mars?",
        ["Europa and Io", "Phobos and Deimos",
         "Titan and Rhea", "Triton and Charon"],
        2
    ),
    (
        "Why does Mars need radiation protection for astronauts?",
        ["No sunlight", "Thin atmosphere and weak global magnetic field",
         "Excessive gravity", "Ocean currents"],
        2
    ),
    (
        "Which power source could be used on Mars?",
        ["Tidal power", "Coal", "Solar power", "Ocean waves"],
        3
    )
]


def knowledge_test():
    print("\nMARS LAB KNOWLEDGE TEST")

    score = 0

    for number, (question, answers, correct) in enumerate(QUIZ, 1):
        print(f"\n{number}. {question}")

        for index, answer in enumerate(answers, 1):
            print(f"{index}. {answer}")

        while True:
            try:
                choice = int(input("Answer (1-4): "))
                if 1 <= choice <= 4:
                    break
            except ValueError:
                pass

            print("Please enter a number from 1 to 4.")

        if choice == correct:
            print("CORRECT!")
            score += 1
        else:
            print(f"Incorrect. Correct answer: {answers[correct - 1]}")

    print(f"\nFINAL SCORE: {score}/{len(QUIZ)}")

    if score == 5:
        print("OUTSTANDING! MARS RESEARCH SPECIALIST!")
    elif score >= 3:
        print("GOOD WORK! KEEP EXPLORING!")
    else:
        print("KEEP LEARNING. TRY AGAIN!")

    return score


def mars_menu():
    while True:
        print("\n" + "=" * 45)
        print("STARCORE MARS RESEARCH LAB")
        print("=" * 45)

        print("1. Mars Research Database")
        print("2. Mars Gravity Calculator")
        print("3. Space Travel Calculator")
        print("4. Habitat Oxygen Calculator")
        print("5. Solar Power Simulator")
        print("6. Asteroid Impact Physics")
        print("7. Knowledge Test")
        print("0. Return to STARCORE")

        choice = input("\nSelect option: ").strip()

        try:
            if choice == "1":
                mars_research()

            elif choice == "2":
                weight = float(input("Earth scale reading (kg): "))
                print(
                    f"Mars scale reading: "
                    f"{mars_weight(weight):.2f} kg"
                )
                print("Your mass remains unchanged.")

            elif choice == "3":
                distance = float(input("Distance in km: "))
                speed = float(input("Speed in km/s: "))

                days = mars_travel_time(distance, speed)

                print(f"Travel estimate: {days:.2f} days")
                print("Simplified constant-speed model.")

            elif choice == "4":
                crew = int(input("Number of astronauts: "))
                days = float(input("Mission duration in days: "))

                oxygen = oxygen_requirement(crew, days)

                print(f"Estimated oxygen volume: {oxygen:,.0f} litres")

            elif choice == "5":
                area = float(input("Solar panel area (m2): "))
                efficiency = float(
                    input("Panel efficiency (e.g. 0.22): ")
                )
                dust = float(input("Dust factor (0 to 1): "))

                output = solar_power(area, efficiency, dust)

                print(f"Estimated output: {output:,.2f} watts")

            elif choice == "6":
                mass = float(input("Object mass in kg: "))
                velocity = float(input("Velocity in km/s: "))

                energy = impact_energy(mass, velocity)

                print(f"Impact kinetic energy: {energy:.3e} joules")

            elif choice == "7":
                knowledge_test()

            elif choice == "0":
                print("Returning to STARCORE.")
                break

            else:
                print("Invalid selection.")

        except (ValueError, OverflowError) as error:
            print(f"Input error: {error}")


def run_mars_lab():
    mars_menu()


if __name__ == "__main__":
    run_mars_lab()
