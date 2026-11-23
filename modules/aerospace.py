def simulate_orbit(altitude_km=400.0):
    """Illustrative circular-orbit estimate; not for flight or mission planning."""
    earth_mu = 3.986004418e14  # m^3/s^2
    earth_radius_m = 6_371_000.0
    radius = earth_radius_m + float(altitude_km) * 1000.0
    import math
    speed = math.sqrt(earth_mu / radius)
    period = 2 * math.pi * math.sqrt(radius**3 / earth_mu)
    return (
        f"Illustrative circular orbit at {altitude_km:.0f} km altitude:\n"
        f"- Orbital speed: {speed / 1000:.3f} km/s\n"
        f"- Orbital period: {period / 60:.1f} minutes\n"
        "Educational estimate only; excludes drag, perturbations and mission constraints."
    )
