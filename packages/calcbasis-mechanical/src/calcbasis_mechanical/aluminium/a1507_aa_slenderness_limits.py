"""mechanical/A-1507 — slenderness limits S1 and S2 (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, STRUCTURE, TEMPER, aa1967, allowable
from ._en1999 import choice, positive

CALC_ID = "mechanical/A-1507"
PLACES = {
    "column": "7",
    "column_outstand": "8",
    "column_plate": "9",
    "column_curved": "10",
    "beam_lateral": "11",
    "tube_bending": "12",
    "rectangular_bar": "13",
    "box_beam": "14",
    "beam_outstand": "15",
    "beam_plate": "16",
    "web_edge_free": "17",
    "web": "18",
    "web_with_stiffener": "19",
    "shear_web": "20",
    "shear_panel": "21",
}


def _formula(v, ctx):
    rule = PLACES[v["place"]]
    shear = rule in ("20", "21")
    tensile = v["tensile_yield"] if rule == "12" else None
    first, s1, s2 = allowable(rule, 1.0e-9, v, v["yield_strength"], tensile)
    out = {
        "limit_second": s2,
        "stress_first": first,
        "stress_second": allowable(rule, s2, v, v["yield_strength"], tensile)[0],
    }
    if s1 is not None:
        out["limit_first"] = s1
    if v["ratio"] is not None:
        out["allowable_stress"] = allowable(rule, v["ratio"], v, v["yield_strength"], tensile)[0]
    if shear:
        ctx.warn("shear_strength", "This is a shear check: the entry must be the shear yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness limits S1 and S2 for aluminium parts (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Limits S1 and S2 between yielding, inelastic buckling and elastic buckling for columns, beams, "
            "plates, tubes and webs of aluminium, by the 1967 US specification."
        ),
        keywords=(
            "aluminum slenderness limits S1 S2",
            "aluminum plate width thickness limit 1967",
            "general formulas allowable stress aluminum table 3.3.6",
            "铝合金 美标 长细比界限 S1 S2",
            "铝合金 美标 宽厚比界限",
        ),
        inputs=(
            choice(
                "place",
                (
                    "Part that is checked, with the ratio in brackets: column (L/r), column_outstand and "
                    "column_plate (b/t), column_curved (R/t), beam_lateral (L_b/r_y), tube_bending (R_b/t), "
                    "rectangular_bar ((d/t)·√(L_b/d)), box_beam (L_b·S_c/I_y), beam_outstand and beam_plate (b/t), "
                    "web_edge_free (b/t), web and web_with_stiffener (h/t), shear_web (h/t), shear_panel (a_e/t)."
                ),
                "column",
                "column_outstand",
                "column_plate",
                "column_curved",
                "beam_lateral",
                "tube_bending",
                "rectangular_bar",
                "box_beam",
                "beam_outstand",
                "beam_plate",
                "web_edge_free",
                "web",
                "web_with_stiffener",
                "shear_web",
                "shear_panel",
            ),
            positive(
                "yield_strength",
                ("Compressive yield strength of the alloy; for shear_web and shear_panel the shear yield strength."),
                "MPa",
                "F_y",
            ),
            positive(
                "tensile_yield",
                "Tensile yield strength for tube_bending, if it is below the compressive one.",
                "MPa",
                "F_ty",
                required=False,
            ),
            TEMPER,
            MODULUS,
            STRUCTURE,
            positive("ratio", "Slenderness ratio of your part, for its allowable stress.", "1", "s", required=False),
        ),
        outputs=(
            Output(
                "limit_first",
                (
                    "Slenderness limit S_1. Up to it the allowable stress is constant. No value if the last formula "
                    "follows directly."
                ),
                "1",
                "S_1",
            ),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
            Output("stress_first", "Allowable stress up to S_1.", "MPa", "F_1"),
            Output("stress_second", "Allowable stress at S_2.", "MPa", "F_2"),
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
        ),
        formulas=(
            "S_1 = (B − n·F_1)/(k·D), or its square for √ ratios",
            "S_2 = C/k (elastic) or k_1·B/(k·D) (crippling), or its square for √ ratios",
            "S_1 ≥ S_2: the last formula starts where it gives F_1",
            "F between the limits: F = (B − D·k·s)/n",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "T",
            "h",
            "e",
            "",
            "p",
            "r",
            "i",
            "n",
            "t",
            "e",
            "d",
            "",
            "t",
            "a",
            "b",
            "l",
            "e",
            "s",
            "",
            "o",
            "f",
            "",
            "t",
            "h",
            "e",
            "",
            "s",
            "p",
            "e",
            "c",
            "i",
            "f",
            "i",
            "c",
            "a",
            "t",
            "i",
            "o",
            "n",
            "",
            "u",
            "s",
            "e",
            "",
            "r",
            "o",
            "u",
            "n",
            "d",
            "e",
            "d",
            "",
            "f",
            "o",
            "r",
            "m",
            "u",
            "l",
            "a",
            "s",
            ",",
            "",
            "s",
            "o",
            "",
            "t",
            "h",
            "e",
            "i",
            "r",
            "",
            "l",
            "i",
            "m",
            "i",
            "t",
            "s",
            "",
            "d",
            "i",
            "f",
            "f",
            "e",
            "r",
            "",
            "a",
            "",
            "l",
            "i",
            "t",
            "t",
            "l",
            "e",
            ".",
        ),
        sources=(aa1967("Tables 3.3.4 to 3.3.6", "General formulas and limits."),),
        related=(
            "mechanical/A-1606",
            "mechanical/A-1607",
            "mechanical/A-2301",
            "mechanical/A-3204",
        ),
        formula=_formula,
    )
)
