"""mechanical/A-3210 — visible buckling and beams with thin flanges (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, COMPRESSIVE_YIELD, MODULUS, STRESS, STRUCTURE, TEMPER, aa1967, allowable, compare, factor
from ._en1999 import bad, choice, need, positive

CALC_ID = "mechanical/A-3210"
PARTS = {
    "outstand_flange": ("15", 5.1),
    "plate_both_edges": ("16", 1.6),
    "column_plate": ("9", 1.6),
    "web": ("18", 0.67),
    "web_with_stiffener": ("19", 0.29),
}


def _formula(v, ctx):
    rule, k = PARTS[v["part"]]
    ratio = v["width"] / v["thickness"]
    strength, _, limit = allowable(rule, ratio, v)
    visible = pi**2 * v["modulus"] / (factor("appearance", v["structure"]) * (k * ratio) ** 2)
    out = {"strength_stress": strength, "visible_stress": visible, "ratio": ratio, "limit_second": limit}
    stress = min(strength, visible) if v["buckles_allowed"] == "no" else strength
    if v["length"] is not None:
        if rule != "15":
            raise bad("The beam check is for outstanding flanges.", "Leave out length, or choose outstand_flange.")
        slender = v["length"] / need(v, "radius_gyration", "The beam check")
        beam = allowable("11", slender, v)[0]
        out["beam_stress"] = beam
        stress = min(stress, beam)
        if ratio > limit and ratio > 0.16 * slender:
            out["reduced_stress"] = (
                pi**2
                * v["modulus"]
                / (factor("yield", v["structure"]) * (slender / 1.2) ** (2.0 / 3.0) * (5.1 * ratio) ** (4.0 / 3.0))
            )
            stress = min(stress, out["reduced_stress"])
    out["allowable_stress"] = stress
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Visible buckling and thin beam flanges of aluminium (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stress that keeps thin aluminium parts free of visible buckles, and the lower stress "
            "of single web beams whose thin flanges buckle, by the 1967 US specification."
        ),
        keywords=(
            "appearance of buckling aluminum allowable stress",
            "local buckling effect on beam strength aluminum",
            "visible buckles thin aluminum sheet",
            "铝合金 美标 屈曲外观 许用应力",
            "铝合金 薄翼缘 梁 局部屈曲 折减",
        ),
        inputs=(
            choice(
                "part",
                (
                    "outstand_flange, plate_both_edges (also in columns) in even compression; web and "
                    "web_with_stiffener in bending."
                ),
                "outstand_flange",
                "plate_both_edges",
                "column_plate",
                "web",
                "web_with_stiffener",
            ),
            positive("width", "Clear width of the part or height of the web.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
            choice(
                "buckles_allowed",
                "no if visible buckles must not appear at working load.",
                "no",
                "yes",
                default="no",
                default_reason="The safe choice where looks matter.",
            ),
            positive(
                "length", "Single web beam: length between side supports of the flange.", "mm", "L_b", required=False
            ),
            positive(
                "radius_gyration", "Single web beam: radius of gyration r_y (A-3202).", "mm", "r_y", required=False
            ),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("visible_stress", "Allowable stress without visible buckles.", "MPa", "F_ab"),
            Output("strength_stress", "Allowable stress for strength.", "MPa", "F_s"),
            Output("beam_stress", "Allowable stress for sideways buckling.", "MPa", "F_b"),
            Output("reduced_stress", "Allowable stress with both effects, where the rule asks for it.", "MPa", "F_rb"),
            Output("utilization", "Stress over allowable stress; at most 1.", "1", "U"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
        ),
        formulas=(
            "F_ab = π²·E/(n_a·(k·b/t)²), k = 1.6, 5.1, 0.67 or 0.29",
            "b/t > S_2 and b/t > 0.16·L_b/r_y: F also ≤ F_rb",
            "F_rb = π²·E/(n_y·(L_b/(1.2·r_y))^(2/3)·(5.1·b/t)^(4/3))",
            "F = smallest value that applies",
            "U = f/F",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "For stocky parts F_ab is higher than the strength value and does not govern.",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 4.7.1 and 4.7.5", "Appearance of buckling and effect on beam strength."),),
        related=(
            "mechanical/A-3204",
            "mechanical/A-3202",
            "mechanical/A-2304",
            "mechanical/A-3702",
        ),
        formula=_formula,
    )
)
