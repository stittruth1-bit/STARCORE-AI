import os
import sys
from datetime import datetime


def titan_shield_report():
    project_root = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    modules_path = os.path.join(project_root, "modules")
    core_path = os.path.join(project_root, "core")

    checks = {
        "Python runtime": sys.version.split()[0],
        "Project directory": project_root,
        "Modules directory": (
            "ONLINE" if os.path.isdir(modules_path) else "MISSING"
        ),
        "Core directory": (
            "ONLINE" if os.path.isdir(core_path) else "MISSING"
        ),
        "Command system": (
            "ONLINE"
            if os.path.isfile(
                os.path.join(core_path, "commands.py")
            )
            else "MISSING"
        ),
        "Main system": (
            "ONLINE"
            if os.path.isfile(
                os.path.join(project_root, "main.py")
            )
            else "MISSING"
        ),
    }

    total, passed = 0, 0

    report = [
        "STARCORE — TITAN SHIELD",
        "SYSTEM HEALTH MONITOR",
        "=" * 32,
        f"Scan time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]

    for name, result in checks.items():
        report.append(f"{name}: {result}")
        total += 1

        if result not in ("MISSING",):
            passed += 1

    report.extend([
        "",
        f"Checks passed: {passed}/{total}",
        "TITAN SHIELD scan complete.",
    ])

    return "\n".join(report)
