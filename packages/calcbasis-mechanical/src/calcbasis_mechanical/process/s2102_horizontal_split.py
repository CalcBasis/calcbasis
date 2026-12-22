"""mechanical/S-2102 — gas and liquid in the cross-section of a horizontal vessel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GAS_FLOW, MECHANICS, positive, segment_area

CALC_ID = "mechanical/S-2102"


def _formula(v, ctx):
    if (v["liquid_level"] is None) == (v["residence_time"] is None):
        raise CalcError(
            "missing_input" if v["liquid_level"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of liquid_level and residence_time.",
            hint="Give the level to get the residence time, or the residence time to get the level.",
        )
    d, length = v["vessel_diameter"] / 1000.0, v["vessel_length"] / 1000.0
    full = math.pi * d**2 / 4.0
    ql, qg = v["liquid_flow"] / 3600.0, v["gas_flow"] / 3600.0
    if v["liquid_level"] is not None:
        level = v["liquid_level"] / 1000.0
        if level >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the liquid level must be below the top of the vessel.",
                hint="The level is measured from the lowest point inside the vessel.",
            )
        area = segment_area(d, level)
    else:
        area = ql * 60.0 * v["residence_time"] / length
        if area >= full:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the vessel is too small for this residence time, even when full. No result is returned.",
                hint="Use a larger or longer vessel, or a shorter time.",
            )
        low, high = 0.0, d
        for _ in range(100):
            level = 0.5 * (low + high)
            if segment_area(d, level) < area:
                low = level
            else:
                high = level
    if level > 0.8 * d:
        ctx.warn("little_gas_space", "Less than a fifth of the height is left for the gas.")
    return {
        "level": 1000.0 * level,
        "level_share": level / d,
        "liquid_area_share": area / full,
        "liquid_residence_time": area * length / ql / 60.0,
        "liquid_velocity": ql / area,
        "gas_velocity": qg / (full - area),
        "gas_residence_time": length * (full - area) / qg,
        "surface_width": 2000.0 * math.sqrt(level * (d - level)),
        "liquid_volume": area * length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas and liquid space in a horizontal separator",
        version="1.0.0",
        summary=(
            "How a liquid level splits the round cross-section of a horizontal vessel: area shares, velocities "
            "and residence times of gas and liquid. Or the level that gives the liquid the residence time it "
            "needs."
        ),
        keywords=(
            "horizontal vessel liquid area",
            "segment area separator",
            "liquid level fraction",
            "half full separator",
            "liquid residence time horizontal",
            "卧式分离器液位",
            "弓形面积",
            "气液截面分配",
            "液相停留时间",
        ),
        inputs=(
            positive("vessel_diameter", "Inside diameter of the vessel.", "mm", "D"),
            positive("vessel_length", "Length the liquid flows through, between the tangent lines.", "mm", "L"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            GAS_FLOW,
            positive(
                "liquid_level",
                "Liquid level from the lowest point inside. Give this or residence_time.",
                "mm",
                "h_l",
                required=False,
            ),
            positive(
                "residence_time",
                "Time the liquid has to stay. Give this or liquid_level.",
                "min",
                "t_r",
                required=False,
            ),
        ),
        outputs=(
            Output("level", "Liquid level.", "mm", "h"),
            Output("level_share", "Level over diameter.", "1", "x_h"),
            Output("liquid_area_share", "Share of the cross-section filled with liquid.", "1", "x_A"),
            Output("liquid_residence_time", "Time the liquid stays.", "min", "t_l"),
            Output("gas_velocity", "Velocity of the gas.", "m/s", "v_g"),
            Output("gas_residence_time", "Time the gas stays.", "s", "t_g"),
            Output("liquid_velocity", "Velocity of the liquid.", "m/s", "v_l"),
            Output("surface_width", "Width of the liquid surface.", "mm", "b"),
            Output("liquid_volume", "Liquid in the shell.", "m**3", "V_l"),
        ),
        formulas=(
            "A_l = R²·arccos((R − h)/R) − (R − h)·√(2·R·h − h²), R = D/2",
            "A_l = Q_l·t_r/L if the time is given, solved for h",
            "x_h = h/D, x_A = 4·A_l/(π·D²)",
            "t_l = A_l·L/Q_l, v_l = Q_l/A_l, V_l = A_l·L",
            "v_g = Q_g/(π·D²/4 − A_l), t_g = L/v_g",
            "b = 2·√[h·(D − h)]",
        ),
        assumptions=(("Level vessel; the heads are left out, which is on the safe side for the times."),),
        limitations=(
            ("With heads and exact volumes use mechanical/V-1012."),
            ("The droplet check of the gas space is mechanical/S-2101."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-2101",
            "mechanical/S-1103",
            "mechanical/V-1012",
        ),
        formula=_formula,
    )
)
