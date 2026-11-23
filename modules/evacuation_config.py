
"""STARCORE shared evacuation configuration."""

import os

DEFAULT_EVACUATION_RATE = 0.10

def load_evacuation_rate():
    value = os.getenv("STARCORE_EVACUATION_RATE")

    if value is None:
        return DEFAULT_EVACUATION_RATE

    try:
        rate = float(value)
    except ValueError:
        raise ValueError(
            "Evacuation rate must be a number between 0 and 1"
        )

    if not 0 < rate <= 1:
        raise ValueError(
            "Evacuation rate must be greater than 0 and at most 1"
        )

    return rate


EVACUATION_RATE = load_evacuation_rate()

