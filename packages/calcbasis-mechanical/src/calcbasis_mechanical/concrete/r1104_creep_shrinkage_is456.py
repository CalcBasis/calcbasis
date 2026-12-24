"""mechanical/R-1104 — Creep and shrinkage of concrete (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    is456,
)

CALC_ID = "mechanical/R-1104"
AGES = ((7.0, 2.2), (28.0, 1.6), (365.0, 1.1))


def _formula(v, ctx):
    f, age = v["concrete_strength"], v["loading_age"]
    if not 7.0 * (1.0 - 1e-9) <= age <= 365.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code gives creep for loading at 7 days to 1 year.",
            hint="Before 7 days the creep is larger than 2.2.",
        )
    place = math.log(min(max(age, 7.0), 365.0))
    creep = AGES[-1][1]
    for (t1, c1), (t2, c2) in zip(AGES, AGES[1:], strict=False):
        if place <= math.log(t2):
            creep = c1 + (c2 - c1) * (place - math.log(t1)) / (math.log(t2) - math.log(t1))
            break
    modulus = 5000.0 * math.sqrt(f)
    stress = v["stress"]
    if stress > f / 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "high_stress",
            "The stress is above one third of the cube strength. Creep then grows faster than the stress, so the real strain is larger.",
        )
    elastic = 1000.0 * stress / modulus
    shrink = v["shrinkage"]
    result = {
        "creep_coefficient": creep,
        "elastic_modulus": modulus,
        "long_term_modulus": modulus / (1.0 + creep),
        "elastic_strain": elastic,
        "creep_strain": creep * elastic,
        "total_strain": (1.0 + creep) * elastic + shrink,
    }
    if v["member_length"] is not None:
        result["shortening"] = result["total_strain"] * v["member_length"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Creep and shrinkage of concrete (IS 456)",
        version="1.0.0",
        summary="Creep coefficient by the age at loading, the shrinkage strain and the lower modulus for loads that last, to IS 456, 6.2.",
        keywords=(
            "creep",
            "creep coefficient",
            "shrinkage strain",
            "long-term modulus",
            "age at loading",
            "IS 456",
            "Indian standard",
            "印度规范",
            "徐变系数",
            "收缩应变",
            "长期弹性模量",
        ),
        inputs=(
            CUBE_STRENGTH,
            positive("loading_age", "Age of the concrete when the load comes on.", "day", "t"),
            zero(
                "stress",
                "Stress in the concrete from the loads that last.",
                "MPa",
                "σ_c",
                "creep coefficient and modulus alone",
            ),
            Param(
                "shrinkage",
                "Total shrinkage strain.",
                unit="mm/m",
                symbol="ε_cs",
                default=0.3,
                default_reason="value of 6.2.4.1 where no tests are at hand",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive("member_length", "Length of the member, for its shortening.", "m", "L", False),
        ),
        outputs=(
            Output("creep_coefficient", "Final creep strain over the elastic strain at loading.", "1", "θ"),
            Output("long_term_modulus", "Modulus for loads that last.", "MPa", "E_ce"),
            Output("total_strain", "Elastic strain, creep and shrinkage together.", "mm/m", "ε"),
            Output("shortening", "Shortening of the member.", "mm", "ΔL"),
            Output("elastic_strain", "Strain at loading.", "mm/m", "ε_el"),
            Output("creep_strain", "Creep strain in the end.", "mm/m", "ε_cc"),
            Output("elastic_modulus", "Short-term modulus.", "MPa", "E_c"),
        ),
        formulas=(
            "θ = 2.2 at 7 days, 1.6 at 28 days, 1.1 at 1 year",
            "E_c = 5000·√f_ck",
            "E_ce = E_c/(1 + θ)",
            "ε_el = σ_c/E_c, ε_cc = θ·ε_el",
            "ε = ε_el + ε_cc + ε_cs",
            "ΔL = ε·L",
        ),
        assumptions=(
            "Between the three ages of the code the creep coefficient is taken along a straight line over the logarithm of the age. The code itself gives no rule for this.",
            "The stress stays the same for the whole life.",
        ),
        limitations=(
            SCOPE_IS,
            "The values are rough. For long spans the code asks for the creep of the real concrete (6.2.5.1).",
            "The bars, which hold back creep and shrinkage, are not counted.",
        ),
        sources=(is456("6.2.3 to 6.2.5", "Modulus, shrinkage and creep."),),
        related=(
            "mechanical/R-1101",
            "mechanical/R-1102",
            "mechanical/R-1105",
        ),
        formula=_formula,
    )
)
