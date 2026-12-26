"""mechanical/A-8201 — section class in fire (EN 1999-1-2)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EPS, LIMITS, PART, PROOF, WELDS, choice, en1999, outside, positive
from ._en1999_fire import ALLOY, EN_FIRE_NOTE, HOTTEST, MODULUS, TWO_HOURS, en1999_fire, interpolate, proof_ratio

CALC_ID = "mechanical/A-8201"


def _formula(v, ctx):
    hot = v["temperature"]
    strength, stiffness = proof_ratio(v["alloy"], hot), interpolate(hot, *MODULUS) / MODULUS[1][0]
    if strength <= 0.0 or stiffness <= 0.0:
        raise outside(CALC_ID, "the metal has no strength left at 550 °C.", "Use a lower temperature.")
    eps = sqrt(250.0 / v["proof_strength"])
    gain = sqrt(stiffness / strength)
    ratios = LIMITS[v["part"], v["buckling_class"], v["welds"]]
    beta, strut = v["slenderness_parameter"], v["member"] == "strut"

    def grade(parameter):
        found = next((k for k, most in enumerate(ratios, 1) if beta <= most * parameter * (1.0 + EPS)), 4)
        return float(max(found, 2) if strut else found)

    normal, fire = grade(eps), grade(eps * gain)
    used = fire if v["use_real_stiffness"] == "yes" else normal
    if used == 4.0:
        ctx.warn("class_4", "The part buckles locally before it yields: use its effective thickness (A-1605).")
    return {
        "section_class": used,
        "class_normal": normal,
        "class_hot": fire,
        "limit_3": ratios[2] * eps * (gain if used == fire and v["use_real_stiffness"] == "yes" else 1.0),
        "strength_ratio": strength,
        "stiffness_ratio": stiffness,
        "parameter_gain": gain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section class of aluminium parts in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Class of a plate part of an aluminium section in fire: as at room temperature, or with the "
            "real loss of strength and stiffness where the national annex allows it."
        ),
        keywords=(
            "cross-section class aluminium fire Eurocode 9",
            "local buckling hot aluminum section fire",
            "EN 1999-1-2 4.2.2.1 classification",
            "铝合金 火灾 截面分类",
            "EN 1999-1-2 高温 截面等级",
        ),
        inputs=(
            choice("member", "beam if the part is compressed by bending, strut by an axial force.", "beam", "strut"),
            PART,
            CLASS,
            WELDS,
            positive("slenderness_parameter", "Slenderness parameter of the part (A-1504).", "1", "β"),
            PROOF,
            ALLOY,
            HOTTEST,
            choice(
                "use_real_stiffness",
                "yes to count the slower loss of stiffness, if the national annex allows it.",
                "no",
                "yes",
                default="no",
                default_reason="Rule of the code without a national annex.",
            ),
        ),
        outputs=(
            Output("section_class", "Class to use; 2 stands for 1 or 2 in struts.", "1", "class"),
            Output("class_normal", "Class at room temperature.", "1", "class_20"),
            Output("class_hot", "Class with the real strength and stiffness.", "1", "class_θ"),
            Output("limit_3", "Largest parameter of class 3.", "1", "β_3"),
            Output("strength_ratio", "Proof strength over its value at 20 °C.", "1", "k_o"),
            Output("stiffness_ratio", "Modulus over its value at 20 °C.", "1", "k_E"),
            Output("parameter_gain", "Gain of the limits by heat.", "1", "g_θ"),
        ),
        formulas=(
            "ε = √(250 MPa/f_o)",
            "g_θ = √(k_E/k_o)",
            "class at room temperature: β against β_1, β_2, β_3 = (table 6.2)·ε",
            "class with real values: the same limits times g_θ",
            "β_3 = (table 6.2)·ε, times g_θ if the real values are used",
        ),
        assumptions=(
            (
                "Critical stress falls with the modulus and yielding with the proof strength, so the limits of "
                "β change with the root of their ratio."
            ),
        ),
        limitations=(
            EN_FIRE_NOTE,
            "The code gives this gain only as a note. A national annex must allow it.",
            TWO_HOURS,
        ),
        sources=(
            en1999_fire("4.2.2.1, tables 1 and 2", "Classification in fire and the note on the real modulus."),
            en1999("6.1.4.4 and table 6.2", "Limits of the section classes."),
        ),
        related=(
            "mechanical/A-1503",
            "mechanical/A-8001",
            "mechanical/A-8002",
            "mechanical/A-8203",
        ),
        formula=_formula,
    )
)
