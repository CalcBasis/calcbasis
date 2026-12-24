"""mechanical/R-1002 — Stress and strain of concrete and bars in a section (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    cube,
    gb50010,
    statics,
    stress_block,
)

CALC_ID = "mechanical/R-1002"


def _formula(v, ctx):
    grade = v["concrete"]
    strength, cubes = CONCRETE[grade][0], cube(grade)
    power = min(2.0 - (cubes - 50.0) / 60.0, 2.0)
    peak = max(0.002 + 0.5 * (cubes - 50.0) * 1e-5, 0.002)
    last = min(0.0033 - (cubes - 50.0) * 1e-5, 0.0033)
    ratio = peak / last
    mean = 1.0 - ratio / (power + 1.0)
    centre = 1.0 - (0.5 - ratio**2 / ((power + 1.0) * (power + 2.0))) / mean
    alpha, beta = stress_block(grade)
    result = {
        "peak_strain": peak,
        "ultimate_strain": last,
        "power": power,
        "alpha_1": alpha,
        "beta_1": beta,
        "curve_area": mean,
        "curve_centre": centre,
        "block_error": 100.0 * (alpha * beta / mean - 1.0),
    }
    if v["concrete_strain"] is not None:
        strain = v["concrete_strain"]
        if strain > last * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: concrete crushes at a strain of {last:.4g}.",
                hint="Strains are pure numbers here: 0.002 stands for 2 mm per metre.",
            )
        result["concrete_stress"] = strength * (1.0 - (1.0 - strain / peak) ** power) if strain < peak else strength
    _, design, modulus = STEEL[v["steel"]]
    result["yield_strain"] = design / modulus
    if v["steel_strain"] is not None:
        if v["steel_strain"] > 0.01 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the strain of tension bars ends at 0.01 (6.2.1).",
                hint="Strains are pure numbers here: 0.01 stands for 10 mm per metre.",
            )
        result["steel_stress"] = min(v["steel_strain"] * modulus, design)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stress and strain of concrete and bars in a section (GB/T 50010)",
        version="1.0.0",
        summary="Stress curve of compressed concrete, its largest strains, the factors of the equal stress block and the stress of a bar at a given strain, to GB/T 50010, 6.2.1 and 6.2.6.",
        keywords=(
            "stress-strain curve",
            "parabola rectangle",
            "ultimate strain",
            "stress block factors",
            "concrete strain",
            "混凝土应力应变关系",
            "极限压应变",
            "等效矩形应力图",
            "α1 β1",
            "本构关系",
            "钢筋应力",
            "GB 50010",
        ),
        inputs=(
            CONCRETE_GRADE,
            not_negative(
                "concrete_strain", "Compressive strain of the concrete at the point you look at.", "1", "ε_c", False
            ),
            Param(
                "steel",
                "Grade of the bar. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            not_negative("steel_strain", "Strain of the bar.", "1", "ε_s", False),
        ),
        outputs=(
            Output("concrete_stress", "Stress of the concrete at this strain.", "MPa", "σ_c"),
            Output("steel_stress", "Stress of the bar at its strain.", "MPa", "σ_s"),
            Output(
                "peak_strain",
                "Strain where the concrete reaches its full stress. Also the limit in even compression.",
                "1",
                "ε_0",
            ),
            Output("ultimate_strain", "Largest strain at the edge of a section in bending.", "1", "ε_cu"),
            Output("power", "Exponent of the curve.", "1", "n"),
            Output("alpha_1", "Stress of the equal block over the design strength.", "1", "α_1"),
            Output("beta_1", "Depth of the equal block over the depth of the neutral axis.", "1", "β_1"),
            Output("curve_area", "Mean stress of the curve over the design strength, at full strain.", "1", "k_1"),
            Output(
                "curve_centre", "Depth of the resultant of the curve over the depth of the neutral axis.", "1", "k_2"
            ),
            Output("block_error", "Force of the block against the force of the curve.", "percent", "Δ"),
            Output("yield_strain", "Strain where the bar reaches its design strength.", "1", "ε_y"),
        ),
        formulas=(
            "σ_c = f_c·(1 − (1 − ε_c/ε_0)^n) for ε_c ≤ ε_0, σ_c = f_c up to ε_cu",
            "n = 2 − (f_cu,k − 50)/60 ≤ 2, ε_0 = 0.002 + 0.5·(f_cu,k − 50)·10⁻⁵ ≥ 0.002",
            "ε_cu = 0.0033 − (f_cu,k − 50)·10⁻⁵ ≤ 0.0033",
            "k_1 = 1 − r/(n + 1), r = ε_0/ε_cu",
            "k_2 = 1 − (1/2 − r²/((n + 1)·(n + 2)))/k_1",
            "Δ = α_1·β_1/k_1 − 1, α_1 = 1.0 and β_1 = 0.8 up to C50, 0.94 and 0.74 for C80, linear between",
            "σ_s = E_s·ε_s ≤ f_y, ε_y = f_y/E_s",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The compressed zone has the same width over its depth for k_1 and k_2.",
        ),
        limitations=(
            SCOPE,
            "The curve is for the strength of sections. The analysis of a whole structure uses other curves (Appendix C).",
            "In even compression the strain ends at ε_0, not at ε_cu.",
        ),
        sources=(
            gb50010(
                "6.2.1, equations (6.2.1-1) to (6.2.1-6)",
                "Curve of the concrete, its strains, and the stress of the bars.",
            ),
            gb50010("6.2.6", "Factors of the equal stress block."),
            statics,
        ),
        related=(
            "mechanical/R-2003",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
