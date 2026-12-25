"""mechanical/C-4505 — Pedestal and walls of a high socket footing (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive

CALC_ID = "mechanical/C-4505"
_WALL = ((800.0, 250.0), (1000.0, 300.0), (1400.0, 350.0), (1600.0, 400.0))  # column side up to, wall, Table 8.2.5


def _formula(v, ctx):
    depth, height = v["column_depth"], v["pedestal_height"]
    long_side, short_side = v["pedestal_length"], v["pedestal_width"]
    if not 600.0 < depth <= 1600.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Table 8.2.5 covers column sides above 600 mm up to 1600 mm.",
            hint="For smaller columns see the usual socket footing, mechanical/C-4504.",
        )
    if long_side < short_side:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: pedestal_length must be the longer side.", hint="Swap the two sides."
        )
    wall = next(t for side, t in _WALL if depth <= side * (1.0 + 1e-9))
    room = (long_side - depth) / 2.0 - 75.0
    if v["wall_thickness"] > room * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with a gap of 75 mm only {room:.4g} mm are left for each wall.",
            hint="Make the pedestal longer or the wall thinner.",
        )
    result = {"least_wall": wall, "wall_utilization": 100.0 * wall / v["wall_thickness"]}
    if v["wall_thickness"] < wall * (1.0 - 1e-9):
        ctx.warn("wall_too_thin", f"The socket wall must be at least {wall:g} mm thick.")
    heavy = v["crane_capacity"] > 750.0 or v["wind_pressure"] > 0.5 or v["rail_level"] > 14.0
    tall = height > 5.0 * (1.0 + 1e-9)
    ratio, above = v["stiffness_ratio"], v["column_height"]
    if (heavy or tall) and ratio is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this building needs stiffness_ratio.",
            hint="E·J of the pedestal over E·J of the column, both about their weak axis.",
        )
    if tall and above is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a pedestal above 5 m needs column_height.",
            hint="Height of the column above the top of the pedestal.",
        )
    rigid = True
    if heavy:
        rigid = ratio >= 10.0 * (1.0 - 1e-9)
    if ratio is not None and above is not None:
        result["displacement_ratio"] = 1.0 + ((1.0 + height / above) ** 3 - 1.0) / ratio
        if tall:
            rigid = rigid and result["displacement_ratio"] <= 1.1 * (1.0 + 1e-9)
    if not rigid:
        ctx.warn(
            "pedestal_too_soft",
            "The pedestal is too soft to be left out of the frame. Calculate the column with three steps, pedestal included, and size the bars for its forces.",
        )
    if v["intensity"] == "9":
        ctx.warn(
            "bars_need_calculation",
            "At intensity 9 the least bars are not enough on their own. Calculate the bars of the pedestal.",
        )
    diameter = 12.0 if long_side <= 1000.0 * (1.0 + 1e-9) else 16.0
    between = max(math.ceil(long_side / 300.0 - 1e-9) - 1.0, 0.0)
    result |= {
        "corner_bar": 20.0,
        "long_side_bar": diameter,
        "long_side_count": between,
        "long_side_steel": between * math.pi * diameter**2 / 4.0,
        "short_side_steel": 0.0005 * long_side * short_side,
        "short_side_count": max(math.ceil(short_side / 300.0 - 1e-9) - 1.0, 0.0),
        "tie_spacing": 150.0 if v["intensity"] in ("8", "9") else 300.0,
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pedestal and walls of a high socket footing (GB 50007)",
        version="1.0.0",
        summary="Wall thickness, bars and stiffness conditions for the pedestal of a high socket footing with a precast column, to GB 50007-2011, 8.2.5.",
        keywords=(
            "high socket footing",
            "pedestal",
            "precast column",
            "socket wall thickness",
            "short column",
            "crane building",
            "高杯口基础",
            "杯口基础",
            "短柱配筋",
            "杯壁厚度",
            "预制柱",
            "高杯口短柱",
            "GB 50007",
        ),
        inputs=(
            positive("column_depth", "Longer side of the column section.", "mm", "h"),
            positive("wall_thickness", "Thickness of the socket wall at its top.", "mm", "t"),
            positive("pedestal_height", "Height of the pedestal from the footing slab to its top.", "m", "H"),
            positive("pedestal_length", "Longer side of the pedestal.", "mm", "h_3"),
            positive("pedestal_width", "Shorter side of the pedestal.", "mm", "b_3"),
            not_negative("crane_capacity", "Lifting capacity of the largest crane; 0 without a crane.", "kN", "G_c"),
            not_negative("rail_level", "Level of the crane rail; 0 without a crane.", "m", "H_r"),
            positive("wind_pressure", "Basic wind pressure.", "kPa", "w_0"),
            Param(
                "intensity",
                "Seismic design intensity; none for sites without seismic design.",
                kind="choice",
                choices=("none", "6", "7", "8", "9"),
            ),
            positive(
                "stiffness_ratio",
                "E·J of the pedestal over E·J of the column, both about the weak axis.",
                "1",
                "r_J",
                False,
            ),
            positive("column_height", "Height of the column above the pedestal.", "m", "H_c", False),
        ),
        outputs=(
            Output("least_wall", "Least thickness of the socket wall.", "mm", "t_min"),
            Output("wall_utilization", "Least over given wall thickness.", "percent", "η_t"),
            Output(
                "displacement_ratio", "Movement of the column head with the pedestal over that without it.", "1", "r_Δ"
            ),
            Output("corner_bar", "Least diameter of the four corner bars.", "mm", "d_c"),
            Output("long_side_bar", "Least diameter of the bars on each long side.", "mm", "d_l"),
            Output("long_side_count", "Bars on each long side between the corners, at 300 mm at most.", "1", "n_l"),
            Output("long_side_steel", "Their area for one long side.", "mm**2", "A_l"),
            Output("short_side_steel", "Least steel of each short side.", "mm**2", "A_s"),
            Output("short_side_count", "Bars on each short side between the corners, 12 mm or thicker.", "1", "n_s"),
            Output("tie_spacing", "Largest spacing of the ties below the socket, 8 mm or thicker.", "mm", "s_t"),
        ),
        formulas=(
            "t_min = 250, 300, 350, 400 mm for h ≤ 800, 1000, 1400, 1600 mm",
            "E_2·J_2/(E_1·J_1) ≥ 10 for heavy cranes or wind",
            "r_Δ = 1 + ((1 + H/H_c)³ − 1)/r_J ≤ 1.1 for H > 5 m",
            "d_l = 12 mm for h_3 ≤ 1000 mm, else 16 mm",
            "A_s = 0.0005·b_3·h_3",
        ),
        assumptions=(
            "The column keeps one section above the pedestal. This gives r_Δ.",
            "A rail above 14 m counts like a heavy crane, because the code gives no case of its own for it.",
            "The gap between column and wall is 75 mm at the top.",
        ),
        limitations=(
            SCOPE,
            "The least bars hold for sites without seismic design and up to intensity 8, when all conditions are met. The forces may need more.",
            "Ties around the socket: 8 mm at 150 mm at most, with a welded mesh at the top.",
            "The depth of the column in the socket and the slab follow from mechanical/C-4504.",
        ),
        sources=(gb50007("8.2.5, Table 8.2.5", "Conditions, wall thickness and bars."),),
        related=(
            "mechanical/C-4504",
            "mechanical/C-4501",
            "mechanical/C-4506",
        ),
        formula=_formula,
    )
)
