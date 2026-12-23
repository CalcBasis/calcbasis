"""mechanical/A-4402 — buckling length of aluminium frame columns (GB 50429-2007)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import (
    COLUMN,
    EPS,
    GB_NOTE,
    HARDENING,
    PROOF,
    YOUNG,
    bad,
    choice,
    gb50429,
    load,
    need,
    perry,
    positive,
)

CALC_ID = "mechanical/A-4402"
NOT_BRACED, STRONG, WEAK = 0.0, 1.0, 2.0


def _formula(v, ctx):
    height, frame = v["height"], v["frame"]

    def column(factor):
        slenderness = factor * height * 1.0e3 / v["radius_of_gyration"]
        relative = slenderness / pi * sqrt(v["proof_strength"] / YOUNG)
        return slenderness, perry(relative, *COLUMN[v["hardening"]])

    if frame != "braced":
        factor = 1.0
        if frame == "sway_first_order":
            factor = need(v, "sway_factor", "A frame without bracing", "Take it from G-2503, sway frame.")
        slenderness, share = column(factor)
        return {
            "frame_class": NOT_BRACED,
            "column_factor": share,
            "length_factor": factor,
            "effective_length": factor * height,
            "slenderness": slenderness,
        }
    held = need(v, "braced_factor", "A braced frame", "Take it from G-2503, braced frame.")
    stiffness = need(v, "bracing_stiffness", "A braced frame")
    with_brace = need(v, "resistance_braced", "A braced frame")
    without = need(v, "resistance_sway", "A braced frame")
    if without > with_brace * (1.0 + EPS):
        raise bad("resistance_sway is above resistance_braced.", "The columns carry less when the frame can sway.")
    needed = 3.0 * (1.2 * with_brace - without)
    slenderness, share = column(held)
    out = {"needed_stiffness": needed, "stiffness_ratio": stiffness / needed}
    if stiffness >= needed * (1.0 - EPS):
        return {
            "frame_class": STRONG,
            "column_factor": share,
            "length_factor": held,
            "effective_length": held * height,
            "slenderness": slenderness,
            **out,
        }
    free = need(v, "sway_factor", "A weakly braced frame", "Take it from G-2503, sway frame.")
    if free < held:
        raise bad("sway_factor is below braced_factor.", "A frame that can sway has the longer buckling length.")
    low = column(free)[1]
    ctx.warn("weak_bracing", "The bracing is not stiff enough to count as strong: the column factor is in between.")
    return {
        "frame_class": WEAK,
        "column_factor": low + (share - low) * stiffness / needed,
        "factor_braced": share,
        "factor_sway": low,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buckling length of aluminium frame columns (GB 50429)",
        version="1.0.0",
        summary=(
            "Decides by GB 50429-2007 whether an aluminium frame counts as free to sway, strongly braced or weakly "
            "braced, and gives the buckling length and the column factor in the plane of the frame."
        ),
        keywords=(
            "aluminium frame column effective length",
            "aluminum braced frame stiffness",
            "strong or weak bracing aluminium",
            "铝合金框架柱 计算长度",
            "铝合金 强支撑框架 弱支撑框架",
            "铝框架柱 稳定系数",
        ),
        inputs=(
            choice(
                "frame",
                "Without bracing and first-order moments, without bracing and second-order moments with the notional "
                "force (A-4401), or braced.",
                "sway_first_order",
                "sway_second_order",
                "braced",
            ),
            positive("height", "Height of the column in the storey.", "m", "h"),
            positive("radius_of_gyration", "Radius of gyration in the plane of the frame.", "mm", "i"),
            HARDENING,
            PROOF,
            positive("sway_factor", "Length factor in a frame that can sway (G-2503).", "1", "μ_0", required=False),
            positive(
                "braced_factor",
                "Length factor in a frame that cannot sway (G-2503).",
                "1",
                "μ_1",
                hard_max=1.0,
                required=False,
            ),
            load(
                "bracing_stiffness",
                "Sway stiffness of the bracing: the horizontal force for a storey tilt of 1.",
                "kN",
                "S_b",
                required=False,
            ),
            positive(
                "resistance_braced",
                "Sum of the axial buckling resistances of all columns of the storey with the braced factor.",
                "kN",
                "ΣN_b",
                required=False,
            ),
            positive("resistance_sway", "The same sum with the sway factor.", "kN", "ΣN_0", required=False),
        ),
        outputs=(
            Output("frame_class", "0 for no bracing, 1 for strong and 2 for weak bracing.", "1", "i_f"),
            Output("column_factor", "Column factor in the plane of the frame, before other reductions.", "1", "φ"),
            Output("length_factor", "Length factor; none for weak bracing.", "1", "μ"),
            Output("effective_length", "Buckling length; none for weak bracing.", "m", "l_0"),
            Output("slenderness", "Slenderness; none for weak bracing.", "1", "λ"),
            Output("needed_stiffness", "Stiffness from which the bracing counts as strong.", "kN", "S_req"),
            Output("stiffness_ratio", "Stiffness over the needed one.", "1", "r_S", intermediate=True),
            Output("factor_braced", "Column factor with the braced length.", "1", "φ_1", intermediate=True),
            Output("factor_sway", "Column factor with the sway length.", "1", "φ_0", intermediate=True),
        ),
        formulas=(
            "l_0 = μ·h, λ = l_0/i, φ from λ and f_02 as in A-2101",
            "no bracing: μ = μ_0 (first order), μ = 1 (second order with notional force)",
            "S_req = 3·(1.2·ΣN_b − ΣN_0)",
            "S_b ≥ S_req: strong bracing, μ = μ_1",
            "S_b < S_req: φ = φ_0 + (φ_1 − φ_0)·S_b/S_req, φ_0 from μ_0, φ_1 from μ_1",
        ),
        assumptions=(
            "Column of one section over the storey, elastic frame, E = 70000 MPa.",
            "φ_1 goes with the braced length and φ_0 with the sway length. The online copy lists them in the other "
            "order, which would make the column weaker the stiffer the bracing is.",
        ),
        limitations=(
            GB_NOTE,
            "Out of the plane of the frame the distance between the points held sideways counts.",
            "The code takes the length factors from annex D of the steel code; G-2503 solves the same equations.",
        ),
        sources=(gb50429("4.5.2, expressions (4.5.2-1) and (4.5.2-2)", "Classes of frames and buckling lengths."),),
        related=("mechanical/G-2503", "mechanical/A-2101", "mechanical/A-4401"),
        formula=_formula,
    )
)
