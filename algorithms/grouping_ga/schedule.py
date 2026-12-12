from math import cos, pi, isfinite


def create_schedule(
    clone_start=13.5,
    clone_end=4.5,
    normal_start=7.5,
    normal_end=1.5,
    frequency=pi / 10
):

    endpoints = [
        clone_start,
        clone_end,
        normal_start,
        normal_end
    ]

    # Validate schedule parameters
    for value in endpoints:

        if not isfinite(value) or value <= 0:
            raise ValueError(
                "Schedule endpoints must be positive finite numbers"
            )

    # Validate frequency
    if not isfinite(frequency) or frequency < 0:
        raise ValueError(
            "Frequency must be finite and nonnegative"
        )

    schedule = {
        "clone_start": clone_start,
        "clone_end": clone_end,
        "normal_start": normal_start,
        "normal_end": normal_end,
        "frequency": frequency
    }

    return schedule

def calculate_rates(generation, horizon, schedule):

    # 1. Calculate algorithm progress
    t = generation / horizon

    # 2. Calculate clone mutation control value
    clone_start = schedule["clone_start"]
    clone_end = schedule["clone_end"]

    clone = clone_start + (clone_end - clone_start) * t

    # 3. Calculate normal mutation baseline
    normal_start = schedule["normal_start"]
    normal_end = schedule["normal_end"]

    normal = normal_start + (normal_end - normal_start) * t

    # 4. Apply oscillation to normal mutation
    frequency = schedule["frequency"]

    oscillation = cos(frequency * generation) ** 2

    normal = normal * oscillation

    return clone, normal

