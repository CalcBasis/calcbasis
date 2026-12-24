"""mechanical/R-3002 — Main, distribution and temperature bars of a slab (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    gb55008,
    limit_depth,
    one_side_steel,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/R-3002"


def _formula(v, ctx):
    grade, steel, h, h0 = v["concrete"], v["steel"], v["thickness"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below thickness.",
            hint="Take off the cover and half a bar.",
        )
    fy = STEEL[steel][1]
    stress = stress_block(grade)[0] * CONCRETE[grade][0]
    found = one_side_steel(v["moment"] * 1e6, 1000.0, h0, stress, fy)
    if found is None or found[1] > limit_depth(grade, steel) * h0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the slab is too thin for this moment.", hint="Make it thicker.")
    lowest = 0.0015 if steel == "HRB500" and v["cantilever"] == "no" else 0.0020
    least = max(lowest, 0.45 * CONCRETE[grade][1] / fy) * 1000.0 * h
    needed = max(found[0], least)
    bar = math.pi * v["bar_diameter"] ** 2 / 4.0
    table = 200.0 if h <= 150.0 else min(1.5 * h, 250.0)
    spacing = min(1000.0 * bar / needed, table)
    real = v["spacing"] if v["spacing"] is not None else spacing
    main = 1000.0 * bar / real
    across = max(0.15 * main, 0.0015 * 1000.0 * h)
    small = math.pi * v["cross_diameter"] ** 2 / 4.0
    result = {
        "steel_needed": needed,
        "steel_by_moment": found[0],
        "least_steel": least,
        "largest_spacing": spacing,
        "steel": main,
        "block_depth": found[1],
        "distribution_steel": across,
        "distribution_spacing": min(1000.0 * small / across, 200.0 if v["point_loads"] == "yes" else 250.0),
        "edge_steel": max(main / 3.0, 1000.0 * math.pi * 16.0 / 200.0),
        "temperature_steel": 0.0010 * 1000.0 * h,
        "temperature_spacing": min(1000.0 * small / (0.0010 * 1000.0 * h), 200.0),
    }
    if real > table * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The main bars may stand at most {table:.4g} mm apart.")
    elif main < needed * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The slab needs {needed:.4g} mm² of main bars per metre.")
    if v["cross_diameter"] < 6.0:
        ctx.warn("thin_cross_bars", "Distribution bars should be at least 6 mm thick.")
    weak_concrete(grade, steel, ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Main, distribution and temperature bars of a slab (GB/T 50010)",
        version="1.0.0",
        summary="Bars of a one-way concrete slab per metre: main bars for a moment with their largest spacing, distribution bars across them, top bars at the edges and bars against shrinkage, to GB/T 50010, 9.1.3 and 9.1.6 to 9.1.8.",
        keywords=(
            "slab reinforcement",
            "distribution bars",
            "temperature reinforcement",
            "shrinkage bars",
            "bar spacing slab",
            "板配筋",
            "分布钢筋",
            "温度钢筋",
            "防裂构造钢筋",
            "板受力钢筋间距",
            "板面构造钢筋",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Design moment per metre of width.", "kN*m/m", "m"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed face to the centre of the main bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            BARS,
            positive("bar_diameter", "Diameter of the main bars.", "mm", "d"),
            positive("spacing", "Spacing of the main bars, if it is known.", "mm", "s", False),
            Param(
                "cross_diameter",
                "Diameter of the distribution and temperature bars.",
                unit="mm",
                symbol="d_c",
                default=8.0,
                default_reason="a usual size",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cantilever",
                "yes: cantilever slab or slab on columns. The lower least steel of HRB500 is then not allowed.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a slab on beams or walls",
            ),
            Param(
                "point_loads",
                "yes: large point loads stand on the slab.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an even load",
            ),
        ),
        outputs=(
            Output("steel_needed", "Main bars that are needed.", "mm**2/m", "a_n"),
            Output("largest_spacing", "Largest spacing of the main bars.", "mm", "s_max"),
            Output("steel", "Main bars at the spacing that is used.", "mm**2/m", "a_s"),
            Output("steel_by_moment", "Main bars from the moment alone.", "mm**2/m", "a_m"),
            Output("least_steel", "Least main bars.", "mm**2/m", "a_min"),
            Output("distribution_steel", "Distribution bars across the main bars.", "mm**2/m", "a_d"),
            Output("distribution_spacing", "Their largest spacing.", "mm", "s_d"),
            Output(
                "edge_steel",
                "Top bars at an edge that counts as free to turn but is cast to a beam or wall.",
                "mm**2/m",
                "a_e",
            ),
            Output(
                "temperature_steel",
                "Bars against shrinkage and temperature in each direction of a face without bars.",
                "mm**2/m",
                "a_t",
            ),
            Output("temperature_spacing", "Their largest spacing.", "mm", "s_t"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
        ),
        formulas=(
            "a_m = α_1·f_c·x/f_y, x = h_0·(1 − √(1 − 2·m/(α_1·f_c·h_0²))) ≤ ξ_b·h_0",
            "a_min = max(0.20 %, 45·f_t/f_y %)·h, 0.15 % in place of 0.20 % with HRB500 on beams or walls",
            "a_n = max(a_m, a_min), a_s = π·d²/4/s",
            "s_max = min(π·d²/4/a_n, s_1), s_1 = 200 mm for h ≤ 150 mm, else min(1.5·h, 250 mm)",
            "a_d = max(0.15·a_s, 0.15 %·h), s_d = min(π·d_c²/4/a_d, 250 mm), 200 mm with large point loads",
            "a_e = max(a_s/3, bars of 8 mm at 200 mm)",
            "a_t = 0.10 %·h, s_t = min(π·d_c²/4/a_t, 200 mm)",
        ),
        assumptions=("The slab carries its load one way, a strip of one metre stands for all.",),
        limitations=(
            SCOPE,
            "In a two-way slab the bars of both directions come from their own moments.",
            "The edge bars reach at least a quarter of the span into the slab (a seventh from a masonry wall).",
            "Slabs on the ground may have less steel; see C-1413.",
            "Crack width and deflection need their own checks.",
        ),
        sources=(
            gb50010("9.1.3 and 9.1.6 to 9.1.8", "Spacing, distribution, edge and temperature bars."),
            gb50010("6.2.10", "Strength in bending."),
            gb55008("4.4.6", "Least main bars."),
        ),
        related=(
            "mechanical/R-3001",
            "mechanical/R-3102",
            "mechanical/C-1413",
        ),
        formula=_formula,
    )
)
