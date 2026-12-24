"""mechanical/A-1113 — permissible stresses from the strengths (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import positive
from ._is8147 import BENDING, IS_NOTE, PROOF_T, ULT, buckling, is8147, no_buckling

CALC_ID = "mechanical/A-1113"


def _formula(v, ctx):
    tension, ultimate = v["proof_tension"], v["ultimate_strength"]
    compression = tension if v["proof_compression"] is None else v["proof_compression"]
    axial = no_buckling(tension, ultimate)
    shear = 0.6 * axial
    _, limit = buckling(1.0, compression, ultimate)
    double = ultimate / 1.4 if v["bearing_strength"] is None else v["bearing_strength"] / 2.5
    return {
        "axial_tension": axial,
        "axial_compression": no_buckling(compression, ultimate),
        "bending_tension": no_buckling(tension, ultimate, BENDING),
        "bending_compression": no_buckling(compression, ultimate, BENDING),
        "shear": shear,
        "average_shear": 0.85 * shear,
        "bearing_double": double,
        "bearing_single": 0.9 * double,
        "buckling_limit": limit,
        "stress_at_limit": 3.4e5 / limit**2,
        "web_limit_first": 590.0 / sqrt(shear),
        "web_limit_second": 1100.0 / sqrt(shear),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Permissible stresses of any aluminium alloy from its strengths (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible stresses in tension, compression, bending, shear and bearing of an aluminium "
            "alloy, and its buckling curve, from the proof stress and tensile strength by appendix F of IS "
            "8147."
        ),
        keywords=(
            "IS 8147 appendix F permissible stress",
            "allowable stress from proof stress aluminium alloy",
            "permissible stress non-standard aluminium alloy",
            "铝合金 印标 许用应力 推导 附录F",
            "铝合金 IS 8147 屈服强度 许用应力",
        ),
        inputs=(
            PROOF_T,
            positive(
                "proof_compression",
                "0.2 % proof stress in compression. Leave out if it equals the value in tension.",
                "MPa",
                "f_2c",
                required=False,
            ),
            ULT,
            positive(
                "bearing_strength",
                "Bearing strength from tests of joints in double shear, if known.",
                "MPa",
                "f_b",
                required=False,
            ),
        ),
        outputs=(
            Output("axial_tension", "Axial tension.", "MPa", "p_t"),
            Output("axial_compression", "Axial compression without buckling.", "MPa", "p_c"),
            Output("bending_tension", "Bending, tension side.", "MPa", "p_bt"),
            Output("bending_compression", "Bending, compression side, without buckling.", "MPa", "p_bc"),
            Output("shear", "Largest shear stress.", "MPa", "p_q"),
            Output("average_shear", "Average shear stress of a web without buckling.", "MPa", "p_q,av"),
            Output("bearing_double", "Bearing of the inner part of a joint in double shear.", "MPa", "p_b"),
            Output("bearing_single", "Bearing in single shear and of the outer parts.", "MPa", "p_b1"),
            Output("buckling_limit", "Slenderness where the hyperbola of the buckling curve starts.", "1", "λ_s"),
            Output("stress_at_limit", "Permissible stress at this slenderness.", "MPa", "p_s"),
            Output(
                "web_limit_first", "Web depth over thickness up to which no upright stiffeners are needed.", "1", "C_1"
            ),
            Output(
                "web_limit_second",
                "Web depth over thickness up to which no lengthwise stiffener is needed.",
                "1",
                "C_2",
            ),
        ),
        formulas=(
            "p_t = 0.44·f_2t + 0.09·f_u, p_c = 0.44·f_2c + 0.09·f_u",
            "p_bt = 0.44·f_2t + 0.14·f_u, p_bc = 0.44·f_2c + 0.14·f_u",
            "p_q = 0.6·p_t, p_q,av = 0.85·p_q",
            "p_b = f_u/1.4 or f_b/2.5, p_b1 = 0.9·p_b",
            "p_s = 0.44·f_2c − 0.02·f_u − 15 N/mm², λ_s = √(3.4·10⁵/p_s)",
            "C_1 = 590/√p_q, C_2 = 1100/√p_q",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "Static loading of metal that is not softened by welding.",
        ),
        limitations=(
            IS_NOTE,
            (
                "The bearing values in table 4 of the code are for single shear and are larger than f_u/1.4 "
                "times 0.9; this appendix is on the safe side."
            ),
            "Reduce the values if the alloy resists cracks badly.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("Appendix F and table 9", "Derivation of permissible stresses."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-1611",
            "mechanical/A-3407",
            "mechanical/A-1006",
        ),
        formula=_formula,
    )
)
