from modules.mars_lab import mars_research
from modules.terafab import terafab_report
from modules.solar_ring import solar_ring_report
from modules.energy_alerts import energy_alerts_overview, test_energy_alert
from modules.wireless_home_power import wireless_report
from modules.fusion_power import fusion_report
from modules.electric_transport import monorail_report
from modules.regional_evacuation import run_regional_analysis
from modules.aerospace import simulate_orbit
from modules.space_intelligence import get_iss_data

from modules.titan_shield import titan_shield_report

HELP = """
STARCORE GLOBAL WATCH COMMANDS

/help
/status
/remember TEXT
/notes
/atlas
/atlas-run
/weather
/rainfall
/river
/orbit
/global
/antarctica
/vostok
/americas
/world
/alerts
/space
/image PATH
/transcribe PATH
/speak TEXT
/nvidia
/quit
/ring_of_fire
/aircraft
/nuclearpower
"""

def handle_command(command, memory, brain):
    parts = command.split(maxsplit=1)

    if command.strip().lower() == "/mars":
        return mars_research()

    if not parts:
        return ""

    name = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if name == "/help":
        return HELP

    if name == "/status":
        return "ONLINE — STARCORE operational."

    if name == "/remember":
        if not arg:
            return "Usage: /remember your note"
        memory.add("note", arg)
        return "Note saved locally."

    if name == "/notes":
        notes = [
            x["content"] for x in memory.items
            if x.get("role") == "note"
        ]
        return "\n".join(f"- {n}" for n in notes) if notes else "No saved notes."

    if name == "/weather":
        from modules.weather import nasa_weather
        return nasa_weather()

    if name == "/rainfall":
        from modules.weather import rainfall_monitor
        return rainfall_monitor()

    if name == "/river":
        from modules.river import river_status
        return river_status()

    if name == "/orbit":
        return simulate_orbit()
    if name == "/aircraft":
        from modules.electric_aircraft import estimate_flight
        result = estimate_flight()
        return (
            "STARCORE — ELECTRIC AIRCRAFT\\n"
            f"Battery: {result['battery_kwh']:.1f} kWh\\n"
            f"Usable energy: {result['usable_energy_kwh']:.1f} kWh\\n"
            f"Endurance: {result['endurance_hours']:.2f} hours\\n"
            f"Theoretical range: {result['estimated_range_km']:.1f} km\\n"
            "SIMULATION ONLY"
        )

    if name == "/nuclearpower":
        from modules.nuclear_space_power import nuclear_space_power
        return nuclear_space_power(arg)

    if name == "/atlas":
        from modules.atlas import atlas_status
        return atlas_status()

    if name == "/atlas-run":
        from modules.atlas import atlas_run
        return str(atlas_run())

    if name == "/global":
        from modules.global_watch import run_watch
        return run_watch("Worldwide")

    if name == "/antarctica":
        from modules.global_watch import run_watch
        return run_watch("Antarctica")

    if name == "/vostok":
        from modules.global_watch import get_weather
        weather = get_weather("Vostok", (-78.46, 106.84))
        return (
            "STARCORE VOSTOK MONITOR\n"
            f"Temperature: {weather['temperature']} C\n"
            f"Wind: {weather['wind']} km/h\n"
            f"Gusts: {weather['gust']} km/h\n"
            f"Time: {weather['time']}"
        )

    if name == "/polar_compare":
        from modules.global_watch import get_weather

        stations = {
            "Vostok": (-78.46, 106.84),
            "South Pole": (-90.0, 0.0),
            "McMurdo": (-77.85, 166.67),
        }

        results = ["STARCORE POLAR COMPARISON"]

        readings = []

        for station, coords in stations.items():
            try:
                w = get_weather(station, coords)
                temp = w["temperature"]
                wind = w["wind"]
                readings.append((station, temp))

                results.append(
                    f"\\n{station}\\n"
                    f"Temperature: {temp} C\\n"
                    f"Wind: {wind} km/h"
                )
            except Exception as error:
                results.append(f"\\n{station}: DATA ERROR - {error}")

        valid = [
            (name, temp) for name, temp in readings
            if isinstance(temp, (int, float))
        ]

        if valid:
            warmest = max(valid, key=lambda x: x[1])
            coldest = min(valid, key=lambda x: x[1])

            results.append(
                f"\\nWarmest: {warmest[0]} ({warmest[1]} C)"
            )
            results.append(
                f"Coldest: {coldest[0]} ({coldest[1]} C)"
            )

        results.append(
            "\\nForecast comparison only; not a climate trend analysis."
        )

        return "\\n".join(results)
    if name == "/space":
        return get_iss_data()

    if name == "/missile_awareness":
        return (
            "STARCORE - MISSILE AWARENESS\n"
            "-----------------------------\n"
            "Purpose: Public safety awareness\n"
            "Missile detection: Not available\n"
            "Military radar: Not accessible\n"
            "Launch prediction: Not available\n"
            "Live threat confirmation: Not available\n\n"
            "SAFETY:\n"
            "Follow official UK emergency alerts.\n"
            "Do not spread unverified reports.\n"
            "Call 999 for an immediate emergency.\n\n"
            "STARCORE status: Awareness information only."
        )

    if name == "/polar_anomaly":
        from modules.polar_anomaly import run_polar_anomaly
        run_polar_anomaly()
        return "Polar anomaly analysis complete."

    if name == "/ring_of_fire":
        from modules.ring_of_fire import run_ring_of_fire
        run_ring_of_fire()
        return "Ring of Fire earthquake analysis complete."

    if name == "/antarctic_ice":
        from modules.antarctic_ice import run_antarctic_ice
        run_antarctic_ice()
        return "Antarctic sea-ice analysis complete."

    if name == "/americas":
        from modules.global_watch import run_watch
        return run_watch("Americas")

    if name == "/world":
        from modules.global_watch import run_watch
        return "\n\n".join(
            run_watch(region)
            for region in ["Antarctica", "Americas", "Worldwide"]
        )

    if name == "/alerts":
        from modules.global_watch import alert_history
        return alert_history()

    if name == "/ruthalert":
        from modules.global_watch import create_ruth_alert
        return create_ruth_alert(arg)

    if name in ("/nvidia", "/nvidia_lab"):
        from modules.nvidia_lab import NvidiaLab
        return NvidiaLab().run(arg or "overview")

    if name == "/image":
        from modules.vision import analyze_image
        return analyze_image(arg)

    if name == "/transcribe":
        from modules.voice import transcribe_audio
        return transcribe_audio(arg)

    if name == "/speak":
        from modules.voice import speak_text
        return speak_text(arg)

    
    if name == "/impact":
        from modules.impact_scenario import ImpactScenario

        output = ["STARCORE IMPACT SCENARIOS — HYPOTHETICAL"]

        for impact_type in ("land", "ocean"):
            scenario = ImpactScenario(
                diameter_m=100,
                density_kg_m3=3000,
                velocity_m_s=20000,
                impact_angle_deg=45,
                location_type=impact_type,
            )

            report = scenario.calculate()
            energy = report["impact_energy"][
                "megatons_tnt_equivalent"
            ]

            output.append(
                f"{impact_type.upper()}: "
                f"{energy:.3f} megatons TNT equivalent"
            )

        output.append("Scenario only — not a live impact forecast.")
        return "\n".join(output)

    if name == "/regional":
        run_regional_analysis()
        return "Regional analysis complete."

    if name == "/monorail":
        return monorail_report()

    if name == "/fusion":
        return fusion_report()

    if name == "/wireless":
        return wireless_report()

    if name == "/energy":
        return energy_alerts_overview()

    if name == "/energy_test":
        return test_energy_alert()

    if name == "/terafab":
        return terafab_report()

    if name == "/titanshield":
        return titan_shield_report()

    if name == "/solarring":
        return solar_ring_report()
