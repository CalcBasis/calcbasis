"""mechanical/R-1001 — Stress-strain curves of concrete in compression and tension (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-1001"


def _formula(v, ctx):
    fc, ft, modulus = v["compressive_strength"], v["tensile_strength"], v["elastic_modulus"]
    result = {}
    if not 20.0 * (1.0 - 1e-9) <= fc <= 80.0 * (1.0 + 1e-9) or not 1.0 * (1.0 - 1e-9) <= ft <= 4.0 * (1.0 + 1e-9):
        ctx.warn(
            "outside_tables",
            "A strength is outside Tables C.2.3 and C.2.4, which end at 20 and 80 MPa in compression and at 1 and 4 MPa in tension. The formulas behind the tables are used all the same.",
        )
    peak = (700.0 + 172.0 * math.sqrt(fc)) * 1e-6
    fall = max(0.157 * fc**0.785 - 0.905, 0.0)
    secant = fc / (modulus * peak)
    if secant >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: elastic_modulus is too small for this strength.",
            hint="Concrete has about 25 500 to 38 000 MPa.",
        )
    power = 1.0 / (1.0 - secant)
    result.update({"peak_strain": 1000.0 * peak, "fall_factor": fall})
    if fall > 0.0:
        result["end_strain"] = 1000.0 * peak * (1.0 + 2.0 * fall + math.sqrt(1.0 + 4.0 * fall)) / (2.0 * fall)
    pull_peak = 65e-6 * ft**0.54
    pull_fall = 0.312 * ft**2
    pull_secant = ft / (modulus * pull_peak)
    result.update({"tension_peak_strain": 1000.0 * pull_peak, "tension_fall_factor": pull_fall})
    if v["compressive_strain"] is not None:
        x = v["compressive_strain"] / 1000.0 / peak
        kept = secant * power / (power - 1.0 + x**power) if x <= 1.0 else secant / (fall * (x - 1.0) ** 2 + x)
        result.update({"compressive_stress": kept * modulus * x * peak, "compressive_damage": 1.0 - kept})
    if v["tensile_strain"] is not None:
        x = v["tensile_strain"] / 1000.0 / pull_peak
        kept = pull_secant * (1.2 - 0.2 * x**5) if x <= 1.0 else pull_secant / (pull_fall * (x - 1.0) ** 1.7 + x)
        result.update({"tensile_stress": kept * modulus * x * pull_peak, "tensile_damage": 1.0 - kept})
        if x > 1.0 + 1e-9:
            ctx.warn(
                "cracked",
                "The strain is beyond the peak in tension. The concrete cracks there, and the strain gathers in one crack.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stress-strain curves of concrete in compression and tension (GB/T 50010)",
        version="1.0.0",
        summary="Stress of plain concrete at a given strain on the full curve, with the falling branch after the peak and the damage value, to GB/T 50010, Annex C.",
        keywords=(
            "stress-strain curve",
            "uniaxial compression",
            "uniaxial tension",
            "softening branch",
            "damage",
            "nonlinear analysis",
            "GB 50010",
            "混凝土本构关系",
            "单轴受压应力应变曲线",
            "单轴受拉应力应变曲线",
            "损伤演化参数",
            "弹塑性分析",
        ),
        inputs=(
            positive(
                "compressive_strength",
                "Strength of the curve in compression: the design, characteristic or mean value, as the analysis needs.",
                "MPa",
                "f_cr",
            ),
            positive("tensile_strength", "Strength of the curve in tension, of the same kind.", "MPa", "f_tr"),
            positive("elastic_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c"),
            not_negative("compressive_strain", "Strain in compression, as a positive number.", "mm/m", "ε", False),
            not_negative("tensile_strain", "Strain in tension, as a positive number.", "mm/m", "ε_t", False),
        ),
        outputs=(
            Output("compressive_stress", "Stress at the compressive strain.", "MPa", "σ"),
            Output("tensile_stress", "Stress at the tensile strain.", "MPa", "σ_t"),
            Output("compressive_damage", "Damage value in compression.", "1", "d_c"),
            Output("tensile_damage", "Damage value in tension.", "1", "d_t"),
            Output("peak_strain", "Strain at the peak in compression.", "mm/m", "ε_cr"),
            Output("end_strain", "Strain on the falling branch where half of the strength is left.", "mm/m", "ε_cu"),
            Output("fall_factor", "Shape of the falling branch in compression.", "1", "α_c"),
            Output("tension_peak_strain", "Strain at the peak in tension.", "mm/m", "ε_tr"),
            Output("tension_fall_factor", "Shape of the falling branch in tension.", "1", "α_t"),
        ),
        formulas=(
            "σ = (1 − d_c)·E_c·ε, x = ε/ε_cr",
            "x ≤ 1: d_c = 1 − ρ_c·n/(n − 1 + x^n), x > 1: d_c = 1 − ρ_c/(α_c·(x − 1)² + x)",
            "ρ_c = f_cr/(E_c·ε_cr), n = 1/(1 − ρ_c)",
            "ε_cr = (700 + 172·√f_cr)·10⁻⁶, α_c = 0.157·f_cr^0.785 − 0.905",
            "ε_cu/ε_cr = (1 + 2·α_c + √(1 + 4·α_c))/(2·α_c)",
            "σ_t = (1 − d_t)·E_c·ε_t, x = ε_t/ε_tr",
            "x ≤ 1: d_t = 1 − ρ_t·(1.2 − 0.2·x⁵), x > 1: d_t = 1 − ρ_t/(α_t·(x − 1)^1.7 + x)",
            "ρ_t = f_tr/(E_c·ε_tr), ε_tr = 65·10⁻⁶·f_tr^0.54, α_t = 0.312·f_tr²",
        ),
        assumptions=(
            "The peak strains and the shapes come from the formulas in the commentary, which are the base of Tables C.2.3 and C.2.4.",
            "The load grows once and slowly. The lateral faces are free.",
        ),
        limitations=(
            SCOPE,
            "For normal concrete at room temperature. Stirrups, repeated loads and lateral stress change the curve.",
            "For the strength of a section use the simpler curve of R-1002.",
        ),
        sources=(
            gb50010("C.2.3", "Curve in tension and its table."),
            gb50010("C.2.4", "Curve in compression and its table."),
        ),
        related=(
            "mechanical/R-1002",
            "mechanical/R-1008",
        ),
        formula=_formula,
    )
)
