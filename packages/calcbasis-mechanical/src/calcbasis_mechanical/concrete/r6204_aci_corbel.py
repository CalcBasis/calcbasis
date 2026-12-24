"""mechanical/R-6204 — Corbel by shear friction (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._aci import (
    FC,
    FY,
    GRADE_60,
    PSI,
    SCOPE_CODES,
    SHEAR,
    WEIGHT,
    WEIGHTS,
    aci318,
    check_depth,
    check_range,
)

CALC_ID = "mechanical/R-6204"
FRICTION = {"monolithic": 1.4, "roughened": 1.0, "not_roughened": 0.6}


def _formula(v, ctx):
    f, d, h, b, a = v["concrete_strength"], v["effective_depth"], v["height"], v["width"], v["load_distance"]
    check_range("aci318_95", f, v["yield_strength"], CALC_ID)
    check_depth(d, h, CALC_ID)
    fy = min(v["yield_strength"], GRADE_60)
    ratio = a / d
    if ratio > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load stands further out than the effective depth.",
            hint="Design it as a cantilever, or make it deeper.",
        )
    force = v["vertical_force"] * 1000.0
    pull = v["horizontal_force"]
    pull = 0.2 * force if pull is None else pull * 1000.0
    if pull > force * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the horizontal pull must not be above the vertical load (11.9.1).",
            hint="Use a strut-and-tie model.",
        )
    if pull < 0.2 * force * (1.0 - 1e-9):
        pull = 0.2 * force
        ctx.warn("pull_raised", "At least 0.2 of the vertical load must be taken as horizontal pull (11.9.3.4).")
    kind = v["concrete_weight"]
    if kind == "normal":
        stress = min(0.2 * f, 800.0 * PSI)
    else:
        stress = min((0.2 - 0.07 * ratio) * f, (800.0 - 280.0 * ratio) * PSI)
    strength = SHEAR * stress * b * d
    if force > strength * (1.0 + 1e-9):
        ctx.warn(
            "corbel_too_small", "The vertical load is above the limit of 11.9.3.2. Make the corbel deeper or wider."
        )
    friction = force / (SHEAR * FRICTION[v["surface"]] * WEIGHTS[kind] * fy)
    moment = force * a + pull * (h - d)
    block_force = SHEAR * 0.85 * f * b
    inner = d**2 - 2.0 * moment / block_force
    if inner <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the moment is too large for this corbel.",
            hint="Make the corbel deeper or wider.",
        )
    depth = d - math.sqrt(inner)
    bending = block_force * depth / (SHEAR * fy)
    tie = pull / (SHEAR * fy)
    least = 0.04 * f / fy * b * d
    main = max(bending + tie, 2.0 / 3.0 * friction + tie, least)
    ties = 0.5 * (main - tie)
    result = {
        "utilization": 100.0 * force / strength,
        "main_steel": main,
        "tie_steel": ties,
        "friction_steel": friction,
        "bending_steel": bending,
        "pull_steel": tie,
        "least_steel": least,
        "design_strength": strength / 1000.0,
        "moment": moment / 1e6,
        "tie_zone": 2.0 / 3.0 * d,
        "least_outer_depth": 0.5 * d,
        "slope_ratio": ratio,
    }
    if v["outer_depth"] is not None and v["outer_depth"] < 0.5 * d * (1.0 - 1e-9):
        ctx.warn(
            "outer_edge_too_thin", "At the outer edge of the bearing the corbel must be at least d/2 deep (11.9.2)."
        )
    for name, need, text in (("steel_area", main, "main steel"), ("tie_area", ties, "closed ties")):
        if v[name] is not None and v[name] < need * (1.0 - 1e-9):
            ctx.warn(f"{name}_too_small", f"The {text} needs at least {need:.4g} mm².")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Corbel by shear friction (ACI 318-95)",
        version="1.0.0",
        summary="Main steel, closed ties, limits and size of a corbel or bracket with a vertical load and a horizontal pull, to ACI 318-95, 11.9.",
        keywords=(
            "corbel",
            "bracket",
            "shear friction",
            "horizontal force",
            "closed ties",
            "precast beam seat",
            "ACI 318",
            "牛腿",
            "剪摩擦",
            "美标牛腿",
            "水平箍筋",
            "受拉纵筋",
            "托座",
        ),
        inputs=(
            positive("vertical_force", "Factored vertical load.", "kN", "V_u"),
            not_negative(
                "horizontal_force",
                "Factored horizontal pull. Leave it out for 0.2 of the vertical load. Count it with the live load factor.",
                "kN",
                "N_uc",
                False,
            ),
            positive("load_distance", "From the face of the column to the vertical load.", "mm", "a"),
            positive("width", "Width of the corbel.", "mm", "b"),
            positive("height", "Height of the corbel at the column.", "mm", "h"),
            positive("effective_depth", "Effective depth at the column.", "mm", "d"),
            positive("outer_depth", "Depth at the outer edge of the bearing area, to check it.", "mm", "h_1", False),
            FC,
            WEIGHT,
            FY,
            Param(
                "surface",
                "Joint between corbel and column: cast together, a hardened surface roughened to about 6 mm (1/4 in), or one that is not roughened.",
                kind="choice",
                choices=("monolithic", "roughened", "not_roughened"),
                default="monolithic",
                default_reason="corbel and column are cast together",
            ),
            positive("steel_area", "Main steel at the top, to check it.", "mm**2", "A_1", False),
            positive("tie_area", "All legs of the closed ties, to check them.", "mm**2", "A_2", False),
        ),
        outputs=(
            Output("utilization", "Vertical load over the largest one for this size.", "percent", "η"),
            Output("main_steel", "Main steel at the top.", "mm**2", "A_s"),
            Output("tie_steel", "Closed ties beside it, all legs.", "mm**2", "A_h"),
            Output("friction_steel", "Steel for shear friction.", "mm**2", "A_vf"),
            Output("bending_steel", "Steel for the moment.", "mm**2", "A_f"),
            Output("pull_steel", "Steel for the horizontal pull.", "mm**2", "A_n"),
            Output("least_steel", "Least main steel.", "mm**2", "A_min"),
            Output("design_strength", "Largest vertical load for this size.", "kN", "φV_n"),
            Output("moment", "Moment at the face of the column.", "kN*m", "M_u"),
            Output("tie_zone", "The ties lie within this depth below the main steel.", "mm", "z_t"),
            Output("least_outer_depth", "Least depth at the outer edge of the bearing.", "mm", "h_m"),
            Output("slope_ratio", "Load distance over effective depth.", "1", "r"),
        ),
        formulas=(
            "φV_n = 0.85·min(0.2·f_ck, 800 psi)·b·d",
            "lightweight: φV_n = 0.85·min((0.2 − 0.07·r)·f_ck, 800 − 280·r)·b·d, r = a/d ≤ 1",
            "A_vf = V_u/(0.85·μ·f_yk), μ = 1.4, 1.0 or 0.6, times 0.85 or 0.75 for lightweight concrete",
            "M_u = V_u·a + N_uc·(h − d), N_uc ≥ 0.2·V_u",
            "A_f from M_u = 0.85·A_f·f_yk·(d − x/2), x = A_f·f_yk/(0.85·f_ck·b)",
            "A_n = N_uc/(0.85·f_yk)",
            "A_s = max(A_f + A_n, 2·A_vf/3 + A_n, A_min), A_min = 0.04·f_ck/f_yk·b·d",
            "A_h = 0.5·(A_s − A_n), z_t = 2·d/3, h_m = d/2",
        ),
        assumptions=(
            "φ is 0.85 for all parts (11.9.3.1).",
            "The steel strength counts up to 60000 psi for all parts, as shear friction asks.",
        ),
        limitations=(
            SCOPE_CODES,
            "The main bars must be welded to a cross bar of the same size, bent back in loops, or anchored in another safe way at the outer end (11.9.6).",
            "The bearing area must not reach beyond the straight part of the main bars or the inner face of the cross bar (11.9.7).",
            "The bearing pressure and the column are not checked.",
        ),
        sources=(
            aci318("11.9", "Brackets and corbels."),
            aci318("11.7.4", "Shear friction."),
        ),
        related=(
            "mechanical/C-4511",
            "mechanical/R-6201",
            "mechanical/R-6202",
            "mechanical/R-6205",
        ),
        formula=_formula,
    )
)
