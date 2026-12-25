"""mechanical/R-1010 — Strength and modulus of concrete with age (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._abroad import (
    CEMENT,
    CEMENT_AGEING,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_age_factor,
    en_mean_tension,
    en_modulus,
)

CALC_ID = "mechanical/R-1010"


def _formula(v, ctx):
    f, age = v["concrete_strength"], v["age"]
    check_range("en1992", f, None, CALC_ID)
    if age < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula does not fit concrete that is younger than one day.",
            hint="Give the age in days.",
        )
    grown = en_age_factor(age, v["cement_class"])
    mean = grown * (f + 8.0)
    tension = grown ** (1.0 if age < 28.0 else 2.0 / 3.0) * en_mean_tension(f)
    result = {
        "age_factor": grown,
        "mean_strength": mean,
        "mean_tension": tension,
        "modulus": grown**0.3 * en_modulus(f) / 1e3,
        "strength_ratio": 100.0 * grown,
    }
    if age >= 28.0:
        result["characteristic_strength"] = f
    elif age > 3.0 and mean > 8.0:
        result["characteristic_strength"] = mean - 8.0
    else:
        ctx.warn(
            "very_young",
            "The code gives no characteristic strength up to 3 days. Test the concrete before you load it.",
        )
    wanted = v["wanted_strength"]
    if wanted is not None:
        rate = CEMENT_AGEING[v["cement_class"]]
        room = 1.0 - math.log(wanted / (f + 8.0)) / rate
        if room <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the concrete never reaches this strength.",
                hint="Lower wanted_strength or use stronger concrete.",
            )
        result["wanted_age"] = 28.0 / room**2
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength and modulus of concrete with age (EN 1992-1-1)",
        version="1.0.0",
        summary="Compressive and tensile strength and modulus of concrete at a given age, for slow, normal and rapid cement, to EN 1992-1-1, 3.1.2 and 3.1.3.",
        keywords=(
            "strength after 7 days",
            "how strong",
            "young concrete",
            "混凝土7天强度",
            "early age strength",
            "strength development",
            "stripping time",
            "age of concrete",
            "modulus at early age",
            "EN 1992",
            "Eurocode 2",
            "早期强度",
            "混凝土龄期",
            "拆模强度",
            "强度增长",
        ),
        inputs=(
            CYLINDER,
            positive("age", "Age of the concrete.", "day", "t"),
            CEMENT,
            positive(
                "wanted_strength",
                "Mean strength that you wait for, for example to remove the formwork.",
                "MPa",
                "f_w",
                False,
            ),
        ),
        outputs=(
            Output("age_factor", "Strength at this age over the strength at 28 days.", "1", "β_cc"),
            Output("strength_ratio", "The same in percent.", "percent", "p"),
            Output("mean_strength", "Mean cylinder strength at this age.", "MPa", "f_cmt"),
            Output(
                "characteristic_strength", "Characteristic strength at this age, for more than 3 days.", "MPa", "f_ckt"
            ),
            Output("mean_tension", "Mean tensile strength at this age.", "MPa", "f_ctmt"),
            Output("modulus", "Modulus of elasticity at this age.", "GPa", "E_cmt"),
            Output("wanted_age", "Age at which the mean strength reaches wanted_strength.", "day", "t_w"),
        ),
        formulas=(
            "β_cc = exp{s·[1 − √(28/t)]}, p = β_cc",
            "s = 0.38 for slow, 0.25 for normal, 0.20 for rapid cement",
            "f_cmt = β_cc·(f_ck + 8)",
            "f_ckt = f_cmt − 8 MPa for 3 < t < 28 days; f_ckt = f_ck from 28 days",
            "f_ctmt = β_cc^α·f_ctm, α = 1 for t < 28 days, 2/3 from 28 days",
            "E_cmt = β_cc^0.3·22·[(f_ck + 8)/10]^0.3 in GPa",
            "t_w = 28/{1 − ln[f_w/(f_ck + 8)]/s}²",
        ),
        assumptions=(
            "The concrete cures at a mean temperature of 20 °C, as in EN 12390.",
            "The strength at 28 days is as ordered.",
        ),
        limitations=(
            SCOPE_EN,
            "Cold weather slows the growth very much. Then use the age corrected for temperature of mechanical/R-1101, or test cubes that cure beside the structure.",
            "Do not use the growth after 28 days to excuse concrete that was too weak at 28 days.",
            "If you design with the strength of an older concrete, the code lowers it by the factor k_t of 0.85.",
        ),
        sources=(
            en1992("3.1.2 (5) to (9)", "Growth of the strength with time."),
            en1992("3.1.3 (3)", "Growth of the modulus."),
        ),
        related=(
            "mechanical/R-1007",
            "mechanical/R-1101",
            "mechanical/C-9502",
        ),
        formula=_formula,
    )
)
