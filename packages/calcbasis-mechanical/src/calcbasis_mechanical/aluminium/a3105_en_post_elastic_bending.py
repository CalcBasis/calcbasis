"""mechanical/A-3105 — bending resistance of aluminium sections beyond the elastic limit (EN 1999-1-1)."""

from __future__ import annotations

from math import log, log10

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, PROOF, bad, choice, en1999, load, need, outside, passes, positive

CALC_ID = "mechanical/A-3105"


def _formula(v, ctx):
    kind, elastic = v["section_class"], v["elastic_modulus"]
    out, shape = {}, None
    if kind in ("1", "2"):
        plastic = need(v, "plastic_modulus", "Classes 1 and 2")
        shape = plastic / elastic
        if shape < 1.0 - EPS:
            raise bad("The plastic modulus is below the elastic one.", "Check the two section moduli.")
    if kind == "1":
        exponent, strain = need(v, "hardening_exponent", "Class 1"), need(v, "ultimate_strain", "Class 1")
        if strain < 4.0 * (1.0 - EPS):
            raise outside(
                CALC_ID,
                "the alloy stretches less than 4 % before it breaks.",
                "Use class 2 or 3 for such a brittle alloy.",
            )
        five = 5.0 - (3.89 + 0.0019 * exponent) / shape ** (0.27 + 0.0014 * exponent)
        ten = shape ** (0.21 * log10(1000.0 * exponent)) * 10.0 ** (0.0796 - 0.0809 * log10(exponent / 10.0))
        factor = ten if strain >= 8.0 * (1.0 - EPS) else five
        out |= {"factor_5": five, "factor_10": ten}
        if 1.0 < five < ten < 10.0:
            bend = log((10.0 - ten) / (5.0 - five)) / log(ten / five)
            share = (5.0 - five) / five**bend
            out["rotation_capacity"] = factor * (1.0 + 2.0 * share * factor ** (bend - 1.0) / (bend + 1.0)) - 1.0
        if v["plastic_modulus_haz"] is not None:
            factor = factor / shape * v["plastic_modulus_haz"] / elastic
    elif kind == "2":
        factor = (v["plastic_modulus_haz"] or plastic) / elastic
    elif kind == "3":
        factor = 1.0
    else:
        factor = need(v, "effective_modulus", "Class 4", "Work it out with the thicknesses of A-1605.") / elastic
        if factor > 1.0 + EPS:
            raise bad("The effective modulus is above the elastic one.", "Check the two section moduli.")
    resistance = factor * elastic * v["proof_strength"] / v["gamma_m1"] / 1.0e6
    out |= {"resistance": resistance, "correction_factor": factor}
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / resistance
        passes(ctx, out["utilization"], "The section")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium bending resistance beyond the elastic limit (EN 1999-1-1)",
        version="1.0.1",
        summary=(
            "Moment that an aluminium section carries when its hardening is used, with a correction factor "
            "for classes 1 to 4 and the rotation capacity, by annexes F and G of Eurocode 9."
        ),
        keywords=(
            "aluminium bending strain hardening annex F",
            "alpha5 alpha10 generalized shape factor aluminum",
            "rotation capacity aluminium section class 1",
            "铝合金 超弹性 受弯承载力",
            "EN 1999 附录 F 附录 G 转动能力",
        ),
        inputs=(
            load("moment", "Design bending moment.", "kN*m", "M_Ed", required=False),
            choice("section_class", "Class of the section in bending (A-1503).", "1", "2", "3", "4"),
            positive("elastic_modulus", "Elastic section modulus.", "mm**3", "W_el"),
            positive("plastic_modulus", "Plastic section modulus, classes 1 and 2.", "mm**3", "W_pl", required=False),
            positive(
                "plastic_modulus_haz",
                "Plastic modulus with the soft zones of welds.",
                "mm**3",
                "W_pl,haz",
                required=False,
            ),
            positive("effective_modulus", "Effective modulus, class 4.", "mm**3", "W_eff", required=False),
            positive(
                "hardening_exponent",
                "Exponent n_p of the stress-strain curve (table 3.2 or A-1302), class 1.",
                "1",
                "n_p",
                hard_max=100.0,
                required=False,
            ),
            positive(
                "ultimate_strain",
                "Strain at failure, such as the smallest elongation of table 3.2, class 1.",
                "percent",
                "ε_u",
                required=False,
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Moment over resistance.", "1", "U"),
            Output("resistance", "Bending resistance.", "kN*m", "M_Rd"),
            Output("correction_factor", "Correction factor on the elastic modulus.", "1", "α_M"),
            Output("factor_5", "Factor at 5 times the elastic curvature.", "1", "α_5"),
            Output("factor_10", "Factor at 10 times the elastic curvature.", "1", "α_10"),
            Output("rotation_capacity", "Plastic over elastic rotation, class 1.", "1", "R"),
        ),
        formulas=(
            "M_Rd = α_M·W_el·f_o/γ_M1, α_0 = W_pl/W_el",
            "α_5 = 5 − (3.89 + 0.0019·n_p)/α_0^(0.27 + 0.0014·n_p)",
            "α_10 = α_0^(0.21·log(1000·n_p))·10^(0.0796 − 0.0809·log(n_p/10))",
            "class 1: α_M = α_10 (ε_u ≥ 8 %), α_5 (4 % ≤ ε_u < 8 %)",
            "class 2: α_M = α_0, class 3: α_M = 1, class 4: α_M = W_eff/W_el",
            "class 1 with welds: α_M·W_pl,haz/W_pl; class 2 with welds: α_M = W_pl,haz/W_el",
            "m = ln((10 − α_10)/(5 − α_5))/ln(α_10/α_5), k = (5 − α_5)/α_5^m",
            "R = α_M·(1 + 2·k·α_M^(m − 1)/(m + 1)) − 1 without welds",
        ),
        assumptions=("The section does not buckle sideways or locally before the moment is reached.",),
        limitations=(
            EN_NOTE,
            (
                "Table F.2 prints the power of α_0 as a factor, formula G.7 as a divisor. Only the divisor "
                "gives a value that grows with α_0, so it is used."
            ),
            ("Formula G.3 prints a product under the logarithm. The quotient used here follows from formula G.4."),
            "The higher moment comes with large deformation: check the deflection.",
            "The annexes are informative; check whether your national annex allows them.",
        ),
        sources=(en1999("annexes F and G", "Behaviour beyond the elastic limit and rotation capacity."),),
        related=(
            "mechanical/A-3101",
            "mechanical/A-1503",
            "mechanical/A-1302",
        ),
        formula=_formula,
    )
)
