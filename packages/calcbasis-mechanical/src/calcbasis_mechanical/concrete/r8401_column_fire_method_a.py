"""mechanical/R-8401 — Fire resistance of a column, method A (EN 1992-1-2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    check_range,
)
from ._fire_en import (
    SCOPE_FIRE,
    en1992_fire,
)

CALC_ID = "mechanical/R-8401"
CLASSES = (30, 60, 90, 120, 180, 240)


def _formula(v, ctx):
    f, fy, b = v["concrete_strength"], v["yield_strength"], v["width"]
    check_range("en1992", f, fy, CALC_ID)
    if v["shape"] == "circle":
        if v["height"] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: a circle has no height.", hint="Enter the diameter as width.")
        h, area, size = b, math.pi * b * b / 4.0, b
    else:
        if v["height"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a rectangle needs height.", hint="Enter the longer side as height."
            )
        b, h = sorted((b, v["height"]))
        if h > 1.5 * b * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula holds up to h = 1.5·b.",
                hint="Use method B or a calculation for a wall.",
            )
        area, size = b * h, 2.0 * b * h / (b + h)
    if size < 200.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula needs a column size b' of at least 200 mm.",
            hint="Make the column larger.",
        )
    steel = v["steel_area"]
    if steel >= 0.04 * area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel must be below 4 % of the column.",
            hint="Method A does not cover more steel.",
        )
    if v["load_level"] is not None:
        if v["force"] is not None or v["strength"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: enter load_level, or force and strength, not both.",
                hint="Leave load_level out.",
            )
        level = v["load_level"]
    else:
        if v["force"] is None or v["strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: force and strength, or load_level, are needed.",
                hint="load_level = 0.7 is a safe first value.",
            )
        level = v["force"] / v["strength"]
    if v["eccentricity"] > 0.15 * b * (1.0 + 1e-9):
        ctx.warn(
            "eccentricity_large",
            "The eccentricity is above 0.15 of the side, which is the recommended limit of method A.",
        )
    acc = v["long_term_factor"]
    omega = steel * fy / 1.15 / (area * acc * f / 1.5)
    load = 83.0 * (1.0 - level * (1.0 + omega) / (0.85 / acc + omega))
    cover = 1.6 * (min(v["axis_distance"], 80.0) - 30.0)
    length = 9.6 * (5.0 - max(v["fire_length"], 2.0))
    width = 0.09 * min(size, 450.0)
    bars = 12.0 if v["bar_count"] > 4 else 0.0
    total = load + cover + length + width + bars
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula gives no fire resistance.",
            hint="Lower the load or make the column larger.",
        )
    time = 120.0 * (total / 120.0) ** 1.8
    result = {
        "fire_resistance": time,
        "fire_class": max((c for c in CLASSES if c <= time * (1.0 + 1e-9)), default=0),
        "load_level_used": level,
        "steel_index": omega,
        "load_term": load,
        "cover_term": cover,
        "length_term": length,
        "size_term": width,
        "bar_term": bars,
    }
    if v["required_time"] is not None:
        result["utilization"] = 100.0 * v["required_time"] / time
        if v["required_time"] > time * (1.0 + 1e-9):
            ctx.warn(
                "too_short",
                "The column does not reach the required time. Move the bars inwards, make the column larger or lower the load.",
            )
    if time > 240.0:
        ctx.warn("above_240", "The code covers standard fires up to 240 minutes. Do not count on more.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fire resistance of a column, method A (EN 1992-1-2)",
        version="1.0.0",
        summary="Time that a reinforced concrete column in a braced building stands a standard fire, by the formula of EN 1992-1-2, 5.3.2.",
        keywords=(
            "fire resistance",
            "column",
            "method A",
            "axis distance",
            "load level",
            "REI",
            "R 90",
            "R 120",
            "EN 1992-1-2",
            "Eurocode 2",
            "抗火",
            "柱耐火极限",
            "方法A",
            "保护层",
        ),
        inputs=(
            positive("force", "Design axial force in the fire.", "kN", "N_Ed", False),
            positive(
                "strength",
                "Design axial strength at normal temperature, with buckling and with the eccentricity of the load.",
                "kN",
                "N_Rd",
                False,
            ),
            Param(
                "load_level",
                "Force in the fire over the strength at normal temperature, instead of the two forces. 0.7 is a safe first value.",
                unit="1",
                symbol="μ_fi",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "shape",
                "Shape of the column.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="most columns",
            ),
            positive("width", "Side of the column, or its diameter.", "mm", "b"),
            positive("height", "The other side of a rectangle.", "mm", "h", False),
            Param(
                "axis_distance",
                "Distance from the face to the centre of the main bars.",
                unit="mm",
                symbol="a",
                hard_min=25.0,
                hard_max=200.0,
            ),
            Param(
                "fire_length",
                "Effective length of the column in the fire. For a fire of more than 30 minutes in a braced building it is half of the storey height, and 0.5 to 0.7 of it on the top floor.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_max=6.0,
            ),
            Param("bar_count", "Number of main bars.", whole=True, unit="1", symbol="n", hard_min=4),
            positive("steel_area", "Area of all main bars.", "mm**2", "A_s"),
            CYLINDER,
            BAR_STRENGTH,
            ALPHA_CC,
            zero(
                "eccentricity", "First-order eccentricity of the force in the fire.", "mm", "e", "a force in the centre"
            ),
            positive("required_time", "Fire resistance that is needed.", "min", "R_req", False),
        ),
        outputs=(
            Output("fire_resistance", "Time until the column fails in the standard fire.", "min", "R"),
            Output(
                "fire_class", "Standard class that this time reaches. 0 if it is below 30 minutes.", "min", "R_class"
            ),
            Output("utilization", "Needed time over this time.", "percent", "η"),
            Output("load_level_used", "Force in the fire over the strength at normal temperature.", "1", "μ_fi"),
            Output("steel_index", "Strength of the bars over that of the concrete.", "1", "ω"),
            Output("load_term", "Part of the load.", "1", "R_ηfi"),
            Output("cover_term", "Part of the axis distance.", "1", "R_a"),
            Output("length_term", "Part of the length.", "1", "R_l"),
            Output("size_term", "Part of the size.", "1", "R_b"),
            Output("bar_term", "Part of the number of bars.", "1", "R_n"),
        ),
        formulas=(
            "R = 120·((R_ηfi + R_a + R_l + R_b + R_n)/120)^1.8 in minutes",
            "R_ηfi = 83·(1 − μ_fi·(1 + ω)/(0.85/α_cc + ω)), μ_fi = N_Ed/N_Rd",
            "R_a = 1.60·(a − 30), a ≤ 80 mm",
            "R_l = 9.60·(5 − l_0), l_0 ≥ 2 m",
            "R_b = 0.09·b', b' = 2·b·h/(b + h) or the diameter, b' ≤ 450 mm",
            "R_n = 0 for 4 bars, 12 for more",
            "ω = A_s·f_yd/(A_c·f_cd), f_yd = f_yk/1.15, f_cd = α_cc·f_ck/1.5",
            "η = R_req/R",
        ),
        assumptions=(
            "Fire acts on all sides of the column, along the standard temperature curve.",
            "A size above 450 mm and an axis distance above 80 mm count only up to these values, which is safe.",
        ),
        limitations=(
            SCOPE_FIRE,
            "For columns in braced buildings that mainly carry axial force, with less than 4 % steel, an eccentricity of at most 0.15 of the side and an effective length up to 6 m.",
            "If the axis distance is 70 mm or more, the code asks for a mesh near the surface (4.5.2).",
            "High strength concrete, and columns that hold up a sway frame, need another method.",
        ),
        sources=(en1992_fire("5.3.2, Expressions (5.6) and (5.7)", "Method A."),),
        related=(
            "mechanical/R-4504",
            "mechanical/R-4501",
            "mechanical/R-8406",
            "mechanical/G-8401",
        ),
        formula=_formula,
    )
)
