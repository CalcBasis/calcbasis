"""mechanical/T-1001 — capacity, diameter and height of a vertical cylindrical tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import WATER, api650, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-1001"


def _formula(v, ctx):
    given = [k for k in ("diameter", "liquid_height", "capacity", "height_ratio") if v[k] is not None]
    if len(given) != 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give exactly two of diameter, liquid_height, capacity and height_ratio.",
            hint=f"{len(given)} of them are given now.",
        )
    d, h, c, x = v["diameter"], v["liquid_height"], v["capacity"], v["height_ratio"]
    if d is None:
        if h is None:
            d = (4.0 * c / (math.pi * x)) ** (1.0 / 3.0)
        elif c is None:
            d = h / x
        else:
            d = math.sqrt(4.0 * c / (math.pi * h))
    if h is None:
        h = x * d if x is not None else c / plan_area(d)
    area = plan_area(d)
    low, high = v["minimum_level"], h - v["overfill_height"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no working volume is left between the lowest and the highest operating level.",
            hint="Lower minimum_level or overfill_height; together they must stay below liquid_height.",
        )
    result = {
        "maximum_capacity": area * h,
        "net_working_capacity": area * (high - low),
        "tank_diameter": d,
        "design_liquid_level": h,
        "normal_fill_level": high,
        "volume_per_height": area,
        "level_ratio": h / d,
    }
    if v["specific_gravity"] is not None:
        result["liquid_mass"] = v["specific_gravity"] * WATER * area * h / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storage tank capacity, diameter and height",
        version="1.0.0",
        summary=(
            "Maximum and net working capacity of a vertical cylindrical storage tank from its diameter and liquid level, or the "
            "diameter and height that hold a wanted volume."
        ),
        keywords=(
            "tank capacity",
            "tank volume",
            "net working capacity",
            "tank diameter for volume",
            "vertical storage tank",
            "储罐容量",
            "储罐容积",
            "公称容积",
            "储罐直径",
            "操作容量",
        ),
        inputs=(
            positive("diameter", "Tank diameter. Give two of the first four inputs.", "m", "D", required=False),
            positive("liquid_height", "Design liquid level above the bottom.", "m", "H", required=False),
            positive("capacity", "Wanted maximum capacity.", "m**3", "C", required=False),
            positive("height_ratio", "Design liquid level over diameter.", None, "x", required=False),
            optional_zero(
                "minimum_level", "Lowest operating level, for example above the outlet.", "m", "h_min", "tank emptied"
            ),
            optional_zero(
                "overfill_height",
                "Height kept free below the design liquid level for overfill protection.",
                "m",
                "h_o",
                "no overfill protection level given",
            ),
            positive("specific_gravity", "Specific gravity of the liquid, for its mass.", None, "G", required=False),
        ),
        outputs=(
            Output("maximum_capacity", "Volume up to the design liquid level.", "m**3", "C_max"),
            Output("net_working_capacity", "Volume between the lowest and the normal fill level.", "m**3", "C_net"),
            Output("tank_diameter", "Tank diameter.", "m", "D"),
            Output("design_liquid_level", "Design liquid level.", "m", "H"),
            Output("normal_fill_level", "Normal fill level, below the overfill protection.", "m", "h_n"),
            Output("volume_per_height", "Volume for each metre of height.", "m**2", "A"),
            Output("level_ratio", "Design liquid level over diameter.", "1", "x"),
            Output("liquid_mass", "Mass of the liquid at the design level.", "t", "m"),
        ),
        formulas=(
            "C_max = A·H, A = π·D²/4",
            "C_net = A·(h_n − h_min), h_n = H − h_o",
            "D = √(4·C/(π·H)) for a given H, D = (4·C/(π·x))^(1/3) for a given x = H/D",
            "m = G·ρ_w·A·H, ρ_w = 1000 kg/m³",
        ),
        assumptions=(
            "Flat bottom and a plain cylinder; the shell plate thickness and parts inside the tank are not deducted.",
        ),
        limitations=(
            "The volume over a coned or sloped bottom is in mechanical/T-1004.",
            "The height for sloshing in an earthquake has to be added where the tank stands in a seismic area.",
        ),
        sources=(
            api650(
                "5.2.6 and Appendix A, Table A-1a",
                "Definitions of maximum and net working capacity, and C = 0.785·D²·H.",
            ),
        ),
        related=("mechanical/T-1004", "mechanical/T-1006", "mechanical/T-2001"),
        formula=_formula,
    )
)
