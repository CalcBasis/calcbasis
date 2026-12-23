"""mechanical/A-1001 — design strength of an aluminium alloy (GB 50429-2007)."""

from __future__ import annotations

from math import floor, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GAMMA, GAMMA_LOCAL, GB_NOTE, bad, gb50429, positive

CALC_ID = "mechanical/A-1001"


def _five(value: float) -> float:
    return 5.0 * floor(value / 5.0 + 0.5 + 1.0e-9)


def _formula(v, ctx):
    proof, tensile, factor = v["proof_strength"], v["tensile_strength"], v["haz_factor"]
    if tensile < proof:
        raise bad("The tensile strength is below the 0.2 % proof strength.", "Swap or check the two strengths.")
    design = proof / GAMMA
    ratio = proof / tensile
    out = {
        "design_strength": design,
        "shear_strength": design / sqrt(3.0),
        "design_strength_rounded": _five(design),
        "shear_strength_rounded": _five(design / sqrt(3.0)),
        "local_strength": tensile / GAMMA_LOCAL,
        "yield_ratio": ratio,
    }
    if factor is not None:
        soft = factor * tensile / GAMMA_LOCAL
        out |= {
            "haz_strength": soft,
            "haz_shear_strength": soft / sqrt(3.0),
            "haz_strength_rounded": _five(soft),
            "haz_shear_strength_rounded": _five(soft / sqrt(3.0)),
        }
    if ratio > GAMMA / GAMMA_LOCAL * (1.0 + EPS):
        ctx.warn(
            "high_yield_ratio",
            f"f_02/f_u = {ratio:.3f} is above 1.2/1.3 = 0.923. Check net sections with f_u/1.3 and gross sections with "
            "f_02/1.2.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of an aluminium alloy (GB 50429)",
        version="1.0.0",
        summary=(
            "Design strengths in tension, compression, bending and shear of an aluminium alloy and of its "
            "heat-affected zone, from the characteristic strengths and the resistance factors of GB 50429-2007."
        ),
        keywords=(
            "aluminium design strength",
            "aluminum alloy partial factor",
            "6061-T6 design strength",
            "resistance factor 1.2 1.3 aluminium",
            "铝合金强度设计值",
            "铝合金抗力分项系数",
            "6061-T6 强度设计值",
        ),
        inputs=(
            positive("proof_strength", "0.2 % proof strength, characteristic value.", "MPa", "f_02"),
            positive("tensile_strength", "Tensile strength, characteristic value.", "MPa", "f_u"),
            positive(
                "haz_factor",
                "Strength factor of the heat-affected zone, for welded parts (A-1201).",
                "1",
                "ρ_haz",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("design_strength", "Design strength in tension, compression and bending.", "MPa", "f"),
            Output("shear_strength", "Design strength in shear.", "MPa", "f_v"),
            Output("haz_strength", "Design strength of the heat-affected zone at a weld.", "MPa", "f_uhaz"),
            Output("haz_shear_strength", "Design shear strength of the heat-affected zone.", "MPa", "f_vhaz"),
            Output("design_strength_rounded", "f to the nearest 5 MPa, as in the table of the code.", "MPa", "f_r"),
            Output("shear_strength_rounded", "f_v to the nearest 5 MPa.", "MPa", "f_vr"),
            Output("haz_strength_rounded", "f_uhaz to the nearest 5 MPa.", "MPa", "f_uhazr"),
            Output("haz_shear_strength_rounded", "f_vhaz to the nearest 5 MPa.", "MPa", "f_vhazr"),
            Output("local_strength", "Tensile strength over 1.3, for net sections.", "MPa", "f_ud", intermediate=True),
            Output("yield_ratio", "Proof strength over tensile strength.", "1", "r_y", intermediate=True),
        ),
        formulas=(
            "f = f_02/1.2, f_v = f/√3",
            "f_uhaz = ρ_haz·f_u/1.3, f_vhaz = f_uhaz/√3",
            "f_ud = f_u/1.3, r_y = f_02/f_u",
        ),
        assumptions=("The code rounds its tables to multiples of 5 MPa. Both values are given.",),
        limitations=(
            GB_NOTE,
            "Service temperature below 100 °C.",
            "Strengths of bolts, rivets and weld metal are not covered.",
        ),
        sources=(
            gb50429(
                "4.3.1, 4.3.2, commentary to 4.3.4 and 7.1.1",
                "Resistance factors 1.2 and 1.3, conversion of the characteristic strengths, limit of the yield ratio.",
            ),
        ),
        related=("mechanical/A-1201", "mechanical/A-2001"),
        formula=_formula,
    )
)
