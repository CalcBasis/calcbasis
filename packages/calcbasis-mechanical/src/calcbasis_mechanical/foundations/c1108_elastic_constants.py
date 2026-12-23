"""mechanical/C-1108 — Elastic constants of a soil."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import gec5, gec12, positive

CALC_ID = "mechanical/C-1108"


def _formula(v, ctx):
    m, nu = v["modulus"], v["poisson"]
    if nu >= 0.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with a Poisson's ratio of 0.5 the volume cannot change, and two of the moduli have no limit.",
            hint="Use a value below 0.5. For quick loading of wet clay G = E/3.",
        )
    beta = (1.0 + nu) * (1.0 - 2.0 * nu) / (1.0 - nu)
    shear, bulk = 2.0 * (1.0 + nu), 3.0 * (1.0 - 2.0 * nu)
    e = m * {"elastic": 1.0, "compression": beta, "shear": shear, "bulk": bulk}[v["known"]]
    return {
        "elastic_modulus": e,
        "compression_modulus": e / beta,
        "shear_modulus": e / shear,
        "bulk_modulus": e / bulk,
        "ratio": beta,
        "rest_pressure": nu / (1.0 - nu),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Elastic constants of a soil",
        version="1.0.0",
        summary="Converts between the elastic modulus, the compression modulus of the oedometer, the shear modulus and the bulk modulus with Poisson's ratio.",
        keywords=(
            "elastic modulus",
            "deformation modulus",
            "constrained modulus",
            "shear modulus",
            "bulk modulus",
            "Poisson's ratio",
            "变形模量",
            "压缩模量",
            "剪切模量",
            "泊松比",
            "弹性模量",
        ),
        inputs=(
            Param(
                "known", "Which modulus is given.", kind="choice", choices=("elastic", "compression", "shear", "bulk")
            ),
            positive("modulus", "Value of this modulus.", "MPa", "M"),
            Param("poisson", "Poisson's ratio.", symbol="ν", hard_min=0.0, hard_max=0.5),
        ),
        outputs=(
            Output("elastic_modulus", "Elastic modulus; the deformation modulus E_0 of Chinese codes.", "MPa", "E"),
            Output("compression_modulus", "Modulus without sideways movement, as in the oedometer.", "MPa", "E_s"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
            Output("bulk_modulus", "Bulk modulus.", "MPa", "K"),
            Output("ratio", "Elastic modulus over compression modulus.", "1", "β"),
            Output("rest_pressure", "Sideways stress over vertical stress when nothing can move sideways.", "1", "K_0"),
        ),
        formulas=(
            "β = (1 + ν)·(1 − 2·ν)/(1 − ν), E = β·E_s",
            "G = E/(2·(1 + ν))",
            "K = E/(3·(1 − 2·ν))",
            "K_0 = ν/(1 − ν)",
        ),
        assumptions=("The soil is elastic and the same in all directions.",),
        limitations=(
            SCOPE,
            "Real soil gets softer with strain. A shear modulus from wave speed is for tiny strains and many times higher than the modulus for a settlement.",
            "Measured compression moduli of stiff clay are often below the theory, because the samples are disturbed.",
            "For the sideways pressure in real ground do not use K_0 from elasticity alone.",
        ),
        sources=(
            gec5("Equation A-15 and 5.4.2.2", "Elastic modulus from the constrained modulus."),
            gec12("5.2.4.1, equation 5-23", "Shear modulus from the elastic modulus."),
        ),
        related=(
            "mechanical/C-1106",
            "mechanical/C-3101",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
