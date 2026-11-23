"""
STARCORE Multi-Hazard Impact Consequence Engine
Version 1.0

Scenario analysis only. Not a live warning or validated forecast.
"""

def assess_impact(energy_mt, impact_type, nuclear_event=False):
    energy_mt = float(energy_mt)
    impact_type = impact_type.lower().strip()

    if energy_mt < 0:
        raise ValueError("Impact energy cannot be negative")

    if impact_type not in ("land", "ocean"):
        raise ValueError("Impact type must be land or ocean")

    report = {
        "system": "STARCORE MULTI-HAZARD IMPACT",
        "scenario_status": "hypothetical",
        "energy_megatons_tnt": round(energy_mt, 3),
        "impact_type": impact_type,
        "hazards": {},
        "limitations": [],
    }

    # Primary physical hazards
    report["hazards"]["blast"] = (
        "Potential severe local or regional blast damage"
        if energy_mt >= 1
        else "Local blast effects possible"
    )

    report["hazards"]["thermal"] = (
        "Thermal radiation and fires may occur near the event"
    )

    report["hazards"]["ground_effects"] = (
        "Cratering, ejecta and seismic effects depend on "
        "impact speed, angle, density and ground properties"
        if impact_type == "land"
        else "Seafloor effects depend on water depth and "
             "whether the impact reaches the seabed"
    )

    # Ocean-specific hazard
    if impact_type == "ocean":
        report["hazards"]["tsunami"] = (
            "Tsunami generation is possible; wave height, "
            "arrival time and coastal inundation are NOT calculated"
        )
        report["limitations"].append(
            "Tsunami model requires impact location, water depth, "
            "impactor geometry, speed, angle and bathymetry"
        )
    else:
        report["hazards"]["tsunami"] = (
            "No direct ocean-impact tsunami model applied"
        )

    # Atmospheric and climate consequences
    report["hazards"]["atmosphere"] = (
        "Dust, vapor and ejecta may affect air quality downwind"
    )

    report["hazards"]["weather"] = (
        "No specific weather forecast generated; "
        "weather response requires atmospheric modelling"
    )

    report["hazards"]["temperature"] = (
        "Local thermal heating possible; global temperature "
        "change cannot be inferred from energy alone"
    )

    report["hazards"]["global_climate"] = (
        "Not determined. Requires ejecta mass, particle size, "
        "composition, altitude and atmospheric residence time"
    )

    # Radiation is kept separate from impact energy
    if nuclear_event:
        report["hazards"]["radiation"] = (
            "Nuclear-source scenario selected. Radiation and "
            "fallout require source yield, material and wind data"
        )
        report["limitations"].append(
            "No radiation dose or fallout plume calculated"
        )
    else:
        report["hazards"]["radiation"] = (
            "No nuclear fallout assumed. Impact energy alone "
            "does not establish radioactive contamination"
        )

    # Humanitarian consequences
    report["hazards"]["humanitarian"] = (
        "Potential displacement, injuries, infrastructure loss, "
        "supply disruption and emergency shelter demand"
    )

    report["limitations"].extend([
        "No geographic location or population exposure supplied",
        "No validated blast-radius or casualty calculation",
        "No live sensor, satellite or emergency-service data used",
        "All outputs are scenario descriptions, not forecasts",
    ])

    return report


def print_report(report):
    print("\n--- STARCORE MULTI-HAZARD REPORT ---")
    print("Status:", report["scenario_status"])
    print("Impact:", report["impact_type"].upper())
    print("Energy:", report["energy_megatons_tnt"], "megatons TNT")

    for hazard, result in report["hazards"].items():
        print(f"\n{hazard.upper()}:")
        print(result)

    print("\nLIMITATIONS:")
    for item in report["limitations"]:
        print("-", item)


if __name__ == "__main__":
    for kind in ("land", "ocean"):
        result = assess_impact(75.086, kind)
        print_report(result)
