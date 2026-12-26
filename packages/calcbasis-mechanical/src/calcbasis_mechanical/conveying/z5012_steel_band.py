"""mechanical/Z-5012 — steel belt conveyor: stress on the drum and least drum diameter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BAND, scope_error

CALC_ID = "mechanical/Z-5012"


def _formula(v, ctx):
    thick, size = v["belt_thickness"], v["drum_diameter"]
    if thick >= size / 10.0:
        raise scope_error(CALC_ID, "the belt is not thin against the drum.", "Check thickness and diameter.")
    plate = 1000.0 * v["modulus"] / (1.0 - v["poisson"] ** 2)
    bend, pull = plate * thick / (size + thick), 1000.0 * v["belt_pull"] / (v["belt_width"] * thick)
    ratio = 1000.0 * v["belt_pull"] / v["belt_width"] / plate
    out = {
        "bending_stress": bend,
        "tension_stress": pull,
        "total_stress": bend + pull,
        # least of plate·t/(D + t) + f/t: t = r·D/(1 - r) with r = sqrt(f/(plate·D))
        "shaft_force": 2.0 * v["belt_pull"],
    }
    share = math.sqrt(ratio / size)
    if share < 0.1:
        out["best_thickness"] = share * size / (1.0 - share)
    if v["allowed_stress"] is not None:
        spare = v["allowed_stress"] - pull
        if spare <= 0.0:
            ctx.warn("pull_too_high", "The pull alone uses up the allowed stress: no drum is large enough.")
        else:
            out["least_diameter"] = max(0.0, plate * thick / spare - thick)
            if out["least_diameter"] > size * (1.0 + 1e-9):
                ctx.warn("drum_too_small", "The drum is smaller than the allowed stress needs.")
    warm = [v["temperature_rise"], v["expansion"], v["centre_distance"]]
    if all(x is not None for x in warm):
        out["take_up_travel"] = 1000.0 * math.prod(warm)
    if v["speed"] is not None and v["centre_distance"] is not None:
        around = 2.0 * v["centre_distance"] + math.pi * (size + thick) / 1000.0
        out["bends_per_day"] = 2.0 * 86400.0 * v["speed"] / around
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel belt conveyor: stress on the drum and least drum diameter",
        version="1.0.0",
        summary="Bending stress of a thin steel belt on its drums, stress from its pull, the least drum diameter for an allowed stress, the growth when it warms up, and the force of the drum shaft.",
        keywords=(
            "steel belt conveyor",
            "steel band",
            "drum diameter",
            "bending stress",
            "oven belt",
            "cooling belt",
            "钢带输送机",
            "钢带",
            "弯曲应力",
            "最小滚筒直径",
            "烘烤炉钢带",
        ),
        inputs=(
            Param(
                "belt_thickness", "Thickness of the belt.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "drum_diameter", "Diameter of the drum.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "belt_pull",
                "Greatest pull in one strand.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed range of stress for the wanted number of bends, for the weakest place such as the weld.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=200.0,
                default_reason="usual for stainless and spring steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson ratio.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param("temperature_rise", "Warming of the belt.", unit="K", symbol="ϑ_r", required=False, hard_min=0.0),
            Param(
                "expansion",
                "Coefficient of thermal expansion.",
                unit="1/K",
                symbol="α_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "centre_distance",
                "Distance between the drums.",
                unit="m",
                symbol="L_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed", "Belt speed.", unit="m/s", symbol="v", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("bending_stress", "Bending stress on the drum.", "MPa", "σ_b"),
            Output("tension_stress", "Stress from the pull.", "MPa", "σ_z"),
            Output("total_stress", "Sum of both on the outer face.", "MPa", "σ"),
            Output("least_diameter", "Least drum diameter for the allowed stress.", "mm", "D_min"),
            Output("best_thickness", "Thickness with the lowest total stress for this pull and drum.", "mm", "t_opt"),
            Output("take_up_travel", "Travel of one drum that takes up the thermal growth.", "mm", "X"),
            Output("shaft_force", "Force on the drum with both strands at this pull.", "kN", "F_W"),
            Output("bends_per_day", "Bends in 24 hours on two drums.", "1", "N_d"),
        ),
        formulas=(
            "σ_b = E·t/((1 − ν²)·(D + t)), σ_z = 1000·F/(b·t)",
            "D_min = E·t/((1 − ν²)·(σ_zul − σ_z)) − t",
            "X = 1000·α_T·ϑ_r·L_c, F_W = 2·F",
        ),
        assumptions=(
            "The belt is flat, lies on the drum over its whole width, and stays elastic.",
            "Drum and guide roller bend the belt the same way.",
        ),
        limitations=(
            "The allowed stress for many bends depends on alloy, finish, weld and temperature: ask the maker of the belt.",
            "Uneven heat across the width and drums out of line add stress at the edges.",
        ),
        sources=(BAND,),
        related=(
            "mechanical/Z-5101",
            "mechanical/Z-5106",
            "mechanical/Z-4301",
        ),
        formula=_formula,
    )
)
