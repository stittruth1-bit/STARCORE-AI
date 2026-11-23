
"""
STARCORE - MISSILE AWARENESS
Civilian warning and preparedness information.
This module does not detect, track, or predict missile launches.
"""

from datetime import datetime, timezone


def run_missile_awareness():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return "\n".join([
        "STARCORE - MISSILE AWARENESS",
        "=" * 38,
        f"Report generated: {now}",
        "",
        "SYSTEM STATUS: INFORMATIONAL ONLY",
        "",
        "Purpose:",
        "Explain public warning information and",
        "support civilian emergency preparedness.",
        "",
        "IMPORTANT LIMITATIONS:",
        "- No missile detection capability",
        "- No military radar access",
        "- No launch prediction",
        "- No live threat confirmation",
        "",
        "OFFICIAL UK INFORMATION:",
        "GOV.UK emergency alerts:",
        "https://www.gov.uk/alerts",
        "",
        "UK emergency guidance:",
        "https://www.gov.uk/government/collections",
        "/emergency-preparedness-guidance",
        "",
        "SAFETY GUIDANCE:",
        "1. Follow official emergency instructions.",
        "2. Keep your phone charged.",
        "3. Know your local shelter options.",
        "4. Do not spread unverified reports.",
        "5. Call 999 for an immediate emergency.",
        "",
        "STARCORE assessment:",
        "No live threat data has been evaluated.",
        "This report is not a threat assessment."
    ])


if __name__ == "__main__":
    print(run_missile_awareness())

