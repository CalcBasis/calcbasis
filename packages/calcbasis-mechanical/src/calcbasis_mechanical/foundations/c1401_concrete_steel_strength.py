"""mechanical/C-1401 — Design strength of concrete and reinforcement (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._concrete import (
    CONCRETE,
    SCOPE_CONCRETE,
    STEEL,
    above_c50,
    cube,
    gb50010,
    limit_depth,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/C-1401"


def _formula(v, ctx):
    grade, steel = v["concrete"], v["steel"]
    fc, ft, ftk = CONCRETE[grade]
    fyk, fy, modulus = STEEL[steel]
    n = cube(grade)
    prism = 0.76 + 0.06 * max(n - 50.0, 0.0) / 30.0
    brittle = 1.0 - 0.13 * max(n - 40.0, 0.0) / 40.0
    alpha, beta = stress_block(grade)
    weak_concrete(grade, steel, ctx)
    return {
        "compressive_strength": fc,
        "tensile_strength": ft,
        "characteristic_compression": round(0.88 * prism * brittle * n, 1),
        "characteristic_tension": ftk,
        "concrete_modulus": 500.0 * round(1e5 / (2.2 + 34.7 / n) / 500.0),
        "steel_strength": fy,
        "characteristic_steel": fyk,
        "stirrup_strength": min(fy, 360.0),
        "steel_modulus": modulus,
        "block_stress_factor": alpha,
        "block_depth_factor": beta,
        "limit_depth": limit_depth(grade, steel),
        "crushing_factor": above_c50(grade, 1.0, 0.8),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of concrete and reinforcement (GB/T 50010)",
        version="1.0.0",
        summary="Design and characteristic strength and elastic modulus of a concrete and a steel grade, with the factors for bending and shear that follow from them.",
        keywords=(
            "concrete grade",
            "design strength of concrete",
            "rebar strength",
            "elastic modulus of concrete",
            "fc ft fy",
            "混凝土强度等级",
            "混凝土强度设计值",
            "钢筋强度设计值",
            "弹性模量",
            "界限受压区高度",
            "GB 50010",
        ),
        inputs=(
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=tuple(STEEL),
            ),
        ),
        outputs=(
            Output("compressive_strength", "Design strength of the concrete in compression.", "MPa", "f_c"),
            Output("tensile_strength", "Design strength of the concrete in tension.", "MPa", "f_t"),
            Output(
                "characteristic_compression", "Characteristic strength of the concrete in compression.", "MPa", "f_ck"
            ),
            Output("characteristic_tension", "Characteristic strength of the concrete in tension.", "MPa", "f_tk"),
            Output("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            Output("steel_strength", "Design strength of the bars in tension and compression.", "MPa", "f_y"),
            Output("characteristic_steel", "Characteristic yield strength of the bars.", "MPa", "f_yk"),
            Output(
                "stirrup_strength",
                "Design strength of the steel for shear, torsion and punching, at most 360 MPa.",
                "MPa",
                "f_yv",
            ),
            Output("steel_modulus", "Elastic modulus of the steel.", "MPa", "E_s"),
            Output("block_stress_factor", "Stress of the rectangular stress block over f_c.", "1", "α_1"),
            Output("block_depth_factor", "Depth of the stress block over the depth of the neutral axis.", "1", "β_1"),
            Output(
                "limit_depth",
                "Depth of the stress block over the effective depth when steel and concrete reach their limits together.",
                "1",
                "ξ_b",
            ),
            Output(
                "crushing_factor",
                "Factor for the strength of the concrete in the limits for shear and local pressure.",
                "1",
                "β_c",
            ),
        ),
        formulas=(
            "f_c, f_t and f_tk from the tables for the grade",
            "f_ck = 0.88·α_c1·α_c2·f_cu, rounded to 0.1 MPa",
            "E_c = 10^5/(2.2 + 34.7/f_cu), rounded to 500 MPa",
            "ε_cu = 0.0033 − (f_cu − 50)·10^-5 ≤ 0.0033",
            "ξ_b = β_1/(1 + f_y/(E_s·ε_cu))",
            "α_1 = 1.0 to 0.94, β_1 = 0.80 to 0.74, β_c = 1.0 to 0.8 between C50 and C80",
        ),
        assumptions=(
            "The bars have a yield point.",
            "The commentary gives the formulas for f_ck and E_c. Rounded, they agree with the tables for all grades from C20 to C80.",
        ),
        limitations=(
            SCOPE_CONCRETE,
            "Columns under a central load may use only 400 MPa in compression for HRB500.",
            "Not for fatigue, fire, prestressing steel or young concrete.",
        ),
        sources=(
            gb50010("4.1.2 to 4.1.5, 4.2.2, 4.2.3 and 4.2.5", "Strengths and elastic moduli."),
            gb50010("6.2.1, 6.2.6, 6.2.7 and 6.3.1", "Factors for bending and shear."),
        ),
        related=(
            "mechanical/C-1403",
            "mechanical/C-1406",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
