"""mechanical/R-1007 — Strength, stiffness and strains of a concrete class (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    check_range,
    en1992,
    en_mean_tension,
    en_modulus,
    en_strains,
)

CALC_ID = "mechanical/R-1007"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, None, CALC_ID)
    tension = en_mean_tension(f)
    strains = en_strains(f)
    share = {"quartzite": 1.0, "limestone": 0.9, "sandstone": 0.7, "basalt": 1.2}[v["aggregate"]]
    modulus = share * en_modulus(f)
    result = {
        "mean_strength": f + 8.0,
        "mean_tension": tension,
        "low_tension": 0.7 * tension,
        "high_tension": 1.3 * tension,
        "modulus": modulus / 1e3,
        "tangent_modulus": 1.05 * modulus / 1e3,
        "peak_strain": 1e3 * strains.peak,
        "crush_strain": 1e3 * strains.crush,
        "parabola_strain": 1e3 * strains.parabola,
        "ultimate_strain": 1e3 * strains.ultimate,
        "exponent": strains.exponent,
        "bilinear_strain": 1e3 * strains.bilinear,
    }
    if v["height"] is not None:
        result["bending_tension"] = max(1.6 - v["height"] / 1000.0, 1.0) * tension
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength, stiffness and strains of a concrete class (EN 1992-1-1)",
        version="1.0.0",
        summary="All values of Table 3.1 of EN 1992-1-1 for one concrete strength: mean and tensile strength, modulus and strains.",
        keywords=(
            "concrete properties",
            "mean strength",
            "tensile strength",
            "modulus of elasticity",
            "flexural tensile strength",
            "ultimate strain",
            "EN 1992",
            "Eurocode 2",
            "欧标混凝土",
            "强度等级",
            "弹性模量",
            "抗拉强度",
        ),
        inputs=(
            CYLINDER,
            Param(
                "aggregate",
                "Rock of the aggregate. It changes the modulus.",
                kind="choice",
                choices=("quartzite", "limestone", "sandstone", "basalt"),
                default="quartzite",
                default_reason="the rock that Table 3.1 is made for",
            ),
            positive("height", "Depth of the member, for the tensile strength in bending.", "mm", "h", False),
        ),
        outputs=(
            Output("mean_strength", "Mean cylinder strength at 28 days.", "MPa", "f_cm"),
            Output("mean_tension", "Mean tensile strength.", "MPa", "f_ctm"),
            Output("low_tension", "Tensile strength that 95 % of the concrete reaches.", "MPa", "f_ctk1"),
            Output("high_tension", "Tensile strength that only 5 % of the concrete exceeds.", "MPa", "f_ctk2"),
            Output("bending_tension", "Mean tensile strength in bending, if height is given.", "MPa", "f_fl"),
            Output("modulus", "Modulus of elasticity, as the slope to 0.4·f_cm.", "GPa", "E_cm"),
            Output("tangent_modulus", "Modulus at the start of the curve, for creep.", "GPa", "E_c"),
            Output("peak_strain", "Strain at the peak of the real curve.", "mm/m", "ε_c1"),
            Output("crush_strain", "Largest strain of the real curve.", "mm/m", "ε_cu1"),
            Output("parabola_strain", "Strain where the parabola for design ends.", "mm/m", "ε_c2"),
            Output("ultimate_strain", "Largest strain for design.", "mm/m", "ε_cu2"),
            Output("exponent", "Exponent of the parabola.", "1", "n"),
            Output("bilinear_strain", "Strain where the bilinear line for design ends.", "mm/m", "ε_c3"),
        ),
        formulas=(
            "f_cm = f_ck + 8 MPa",
            "f_ctm = 0.30·f_ck^(2/3) for f_ck ≤ 50 MPa; f_ctm = 2.12·ln(1 + f_cm/10) above",
            "f_ctk1 = 0.7·f_ctm, f_ctk2 = 1.3·f_ctm",
            "f_fl = max(1.6 − h/1000, 1)·f_ctm",
            "E_cm = α_E·22·(f_cm/10)^0.3 in GPa, E_c = 1.05·E_cm",
            "α_E = 1.0 for quartzite, 0.9 for limestone, 0.7 for sandstone, 1.2 for basalt",
            "ε_c1 = min(0.7·f_cm^0.31, 2.8)",
            "ε_cu1 = 3.5 for f_ck ≤ 50 MPa; ε_cu1 = 2.8 + 27·[(98 − f_cm)/100]⁴ above",
            "ε_c2 = 2.0 for f_ck ≤ 50 MPa; ε_c2 = 2.0 + 0.085·(f_ck − 50)^0.53 above",
            "ε_cu2 = 3.5 for f_ck ≤ 50 MPa; ε_cu2 = 2.6 + 35·[(90 − f_ck)/100]⁴ above",
            "n = 2.0 for f_ck ≤ 50 MPa; n = 1.4 + 23.4·[(90 − f_ck)/100]⁴ above",
            "ε_c3 = 1.75 for f_ck ≤ 50 MPa; ε_c3 = 1.75 + 0.55·(f_ck − 50)/40 above",
        ),
        assumptions=(
            "The concrete is 28 days old and made as EN 206 asks.",
            "Strains are in mm/m and count as positive in compression.",
        ),
        limitations=(
            "The table of the code gives rounded values. The formulas give the values before rounding.",
            "The modulus depends on the aggregate and can differ from this value. Test it if the sag or the shortening matters much.",
            "For design strengths see mechanical/C-1402. For young or old concrete see mechanical/R-1010.",
        ),
        sources=(
            en1992("3.1.2", "Strength, with Table 3.1."),
            en1992("3.1.3", "Modulus and the effect of the aggregate."),
            en1992("3.1.8", "Tensile strength in bending."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/R-1010",
            "mechanical/R-1008",
        ),
        formula=_formula,
    )
)
