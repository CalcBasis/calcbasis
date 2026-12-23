"""mechanical/C-5106 — Smallest thickness and steel of a raft (GB 50007, GB 55003)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import cube
from ._gb import gb50007, gb55003, jgj6, positive
from ._raft_slab import GRADE

CALC_ID = "mechanical/C-5106"
SCOPE = "Follows GB 50007-2011, 8.4, JGJ 6-2011, 6.2, and GB 55003-2021, 6.3.5."


def _formula(v, ctx):
    h, span, clear = v["height"], v["span"], v["clear_short_span"]
    flat = v["raft"] == "flat"
    if flat == (clear is not None):
        raise CalcError(
            "invalid_value" if flat else "missing_input",
            f"{CALC_ID}: clear_short_span belongs to a raft with beams.",
            hint="It is the clear short side of the largest panel between the beams.",
        )
    strength = 500.0 if flat else max(400.0, 1000.0 * clear / 14.0)
    stiff = 1000.0 * span / 6.0
    least = 0.0015 * 1000.0 * h
    bottom, top, support = v["bottom_through"], v["top_through"], v["bottom_support"]
    result = {"least_height": strength, "stiff_height": stiff, "least_steel": least}
    if h < strength * (1.0 - 1e-9):
        ctx.warn("raft_too_thin", f"The slab must be at least {strength:.4g} mm thick.")
    deep = h if flat else v["beam_height"]
    if deep is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a raft with beams needs beam_height.",
            hint="Its ratio to the span decides about the straight line of pressure.",
        )
    if deep < stiff * (1.0 - 1e-9):
        ctx.warn(
            "not_stiff",
            f"The {'slab' if flat else 'beam'} is less than 1/6 of the span deep ({stiff:.4g} mm). Calculate the raft on elastic ground (8.4.14).",
        )
    if cube(v["concrete"]) < 30.0:
        ctx.warn("concrete_too_weak", "A raft needs concrete of at least C30 (GB 55003, 6.3.5).")
    if bottom is not None:
        result["bottom_ratio"] = 100.0 * bottom / (1000.0 * h)
        if bottom < least * (1.0 - 1e-9):
            ctx.warn("bottom_steel_low", f"The through bars at the bottom need at least {least:.4g} mm² per metre.")
    if top is not None:
        result["top_ratio"] = 100.0 * top / (1000.0 * h)
        if top < least * (1.0 - 1e-9):
            ctx.warn("top_steel_low", f"The through bars at the top need at least {least:.4g} mm² per metre.")
    if support is not None:
        result["through_needed"] = max(support / 3.0, least)
        if bottom is not None and bottom < support / 3.0 * (1.0 - 1e-9):
            ctx.warn(
                "too_few_through",
                "At least a third of the bottom bars at the supports must run through the whole span.",
            )
    if h > 2000.0 * (1.0 + 1e-9):
        result["middle_mesh"] = 0.25 * 3.141592653589793 * 12.0**2 / 0.3
        ctx.warn(
            "mesh_in_the_middle",
            "A raft thicker than 2000 mm should have a mesh of at least 12 mm bars at 300 mm or less in the middle of its thickness (8.4.10).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest thickness and steel of a raft (GB 50007, GB 55003)",
        version="1.0.0",
        summary="Smallest thickness, concrete grade and bars of a flat raft or of the slab of a raft with beams, and the check of bars that you give, to GB 50007-2011, 8.4, and GB 55003-2021, 6.3.5.",
        keywords=(
            "raft thickness",
            "minimum reinforcement",
            "raft detailing",
            "through bars",
            "minimum steel ratio",
            "筏板最小厚度",
            "最小配筋率",
            "贯通钢筋",
            "构造要求",
            "混凝土强度等级",
            "平板式筏基",
            "梁板式筏基",
            "GB 55003",
        ),
        inputs=(
            Param(
                "raft",
                "flat: a slab of even thickness. with_beams: a slab with beams between the columns.",
                kind="choice",
                choices=("flat", "with_beams"),
                default="flat",
                default_reason="a slab without beams",
            ),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("span", "Largest distance between the centres of columns.", "m", "l"),
            positive("beam_height", "with_beams: height of the beams of the raft.", "mm", "h_b", False),
            positive("clear_short_span", "with_beams: clear short side of the largest panel.", "m", "l_n1", False),
            GRADE,
            positive("bottom_support", "Bottom bars at the columns, all together.", "mm**2/m", "A_sb", False),
            positive("bottom_through", "Bottom bars that run through the whole span.", "mm**2/m", "A_sbt", False),
            positive("top_through", "Top bars that run through the whole span.", "mm**2/m", "A_st", False),
        ),
        outputs=(
            Output("least_height", "Smallest thickness of the slab.", "mm", "h_min"),
            Output("stiff_height", "Depth of slab or beam from which the pressure may run straight.", "mm", "h_1"),
            Output("least_steel", "Smallest through bars at the top and at the bottom, each.", "mm**2/m", "A_min"),
            Output("through_needed", "Bottom bars that must run through the whole span.", "mm**2/m", "A_n"),
            Output("bottom_ratio", "Ratio of the through bars at the bottom.", "percent", "ρ_b"),
            Output("top_ratio", "Ratio of the through bars at the top.", "percent", "ρ_t"),
            Output("middle_mesh", "Smallest mesh in the middle of a very thick raft, each way.", "mm**2/m", "A_m"),
        ),
        formulas=(
            "flat: h ≥ h_min = 500 mm",
            "with_beams: h_min = max(400 mm, l_n1/14)",
            "h_1 = l/6, for h or h_b",
            "A_sbt ≥ A_n = max(A_sb/3, A_min)",
            "A_st ≥ A_min = 0.15 %·h",
            "ρ_b = A_sbt/h, ρ_t = A_st/h",
            "h > 2000 mm: A_m = π/4·(12 mm)²/300 mm",
            "concrete ≥ C30",
        ),
        assumptions=("The bars are counted per metre of width over the full thickness of the slab.",),
        limitations=(
            SCOPE,
            "The loads decide more often than these smallest values: check punching, shear and bending.",
            "A third of the bottom bars running through is a should for flat rafts and rafts with beams; the ratio of 0.15 % is a must.",
        ),
        sources=(
            gb50007("8.4.7, 8.4.10, 8.4.12, 8.4.14 to 8.4.16", "Thickness, mesh in the middle, bars that run through."),
            gb55003("6.3.5", "Concrete of at least C30 and 0.15 % of through bars."),
            jgj6("6.2.2, 6.2.5, 6.2.10", "The same thicknesses."),
        ),
        related=(
            "mechanical/C-5102",
            "mechanical/C-5105",
            "mechanical/C-5107",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
