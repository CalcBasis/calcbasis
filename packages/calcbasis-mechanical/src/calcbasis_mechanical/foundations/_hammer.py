"""Forging hammers to GB 50040 (IDs C-8301, C-8302)."""

from __future__ import annotations

import math

from calcbasis import CalcError

G = 9.80665
REBOUND = {"die_steel": 0.5, "die_nonferrous": 0.35, "open": 0.4}


def impact_speed(v: dict, calc_id: str) -> float:
    """Speed of the falling weight at impact in m/s (6.1.6)."""
    drive = v["drive"]
    needs = {
        "single_acting": ("stroke",),
        "double_acting": ("stroke", "steam_pressure", "piston_area"),
        "energy": ("blow_energy",),
        "given": ("impact_speed",),
    }[drive]
    lacking = [n for n in needs if v[n] is None]
    if lacking:
        raise CalcError(
            "missing_input", f"{calc_id}: {drive} needs {', '.join(lacking)}.", hint="See the choice for drive."
        )
    weight = v["falling_weight"]
    if drive == "single_acting":
        return 0.9 * math.sqrt(2.0 * G * v["stroke"])
    if drive == "double_acting":
        push = v["steam_pressure"] * v["piston_area"]
        return 0.65 * math.sqrt(2.0 * G * v["stroke"] * (push + weight) / weight)
    if drive == "energy":
        return math.sqrt(2.2 * G * v["blow_energy"] / weight)
    return v["impact_speed"]
