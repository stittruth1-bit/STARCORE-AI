from datetime import datetime, timezone

ENERGY_CATEGORIES = [
    "Electricity grid",
    "Renewable generation",
    "Fusion development",
    "Power station incidents",
    "Energy prices",
    "Home energy efficiency",
]

def energy_alerts_overview():
    lines = [
        "STARCORE ENERGY ALERTS",
        "======================",
        "Monitoring categories:",
    ]

    for category in ENERGY_CATEGORIES:
        lines.append(" - " + category)

    lines.extend([
        "",
        "STATUS: Alert module initialised.",
        "LIVE FEEDS: Not connected.",
        "No live warnings are currently verified.",
    ])

    return "\n".join(lines)

def test_energy_alert():
    timestamp = datetime.now(timezone.utc).isoformat()

    return (
        "STARCORE ENERGY ALERT TEST\n"
        "==========================\n"
        "Time: " + timestamp + "\n"
        "Level: WATCH\n"
        "Message: Test alert engine operational.\n"
        "Status: TEST - NOT A LIVE WARNING"
    )
