"""mechanical/G-4202 — in-plane stability of a solid-web beam-column, GB 50017 clause 8.2.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4202"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.1",
    note="Stability in the plane of bending of a solid-web member in compression and bending, N/(φ_x·A·f) + β_mx·M_x/(γ_x·W_1x·(1 − 0.8·N/N'_Ex)·f) ≤ 1.0 with N'_Ex = π²·E·A/(1.1·λ_x²). Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    n, area, f = v["axial_force"], v["area"], v["design_strength"]
    euler = math.pi**2 * v["elastic_modulus"] * area / (1.1 * v["slenderness_x"] ** 2) / 1000.0
    amplifier = 1.0 - 0.8 * n / euler
    if amplifier <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the axial force ({n:g} kN) is at or above "
            f"N'_Ex/0.8 = {euler / 0.8:.0f} kN, so the amplified moment is unbounded. No result is returned.",
            hint="The member is too slender for this force; reduce the slenderness or the force.",
        )
    axial_term = n * 1000.0 / (v["stability_factor_x"] * area * f)
    bending_term = v["beta_mx"] * v["moment_x"] * 1.0e6 / (v["gamma_x"] * v["section_modulus_1x"] * amplifier * f)
    out = {
        "utilization": axial_term + bending_term,
        "axial_term": axial_term,
        "bending_term": bending_term,
        "euler_force": euler,
    }
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The in-plane stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="In-plane stability of beam-columns (GB 50017 8.2.1)",
        version="1.0.0",
        summary=(
            "Stability check in the plane of bending of a solid-web steel member under compression and bending "
            "about its x axis by GB 50017 clause 8.2.1: N/(φ_x·A·f) + β_mx·M_x/(γ_x·W_1x·(1 − 0.8·N/N'_Ex)·f) "
            "≤ 1.0, with N'_Ex = π²·E·A/(1.1·λ_x²). The stability factor φ_x comes from clause 7.2.1 (G-2302) "
            "and the equivalent moment factor β_mx from the moment diagram."
        ),
        keywords=(
            "GB 50017",
            "beam-column stability",
            "in-plane stability",
            "equivalent moment factor",
            "beta mx",
            "国标",
            "压弯构件",
            "压弯构件稳定",
            "弯矩作用平面内稳定",
            "等效弯矩系数",
            "欧拉临界力",
        ),
        inputs=(
            Param(
                "axial_force", "Design axial compression.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "moment_x",
                "Largest design bending moment in the member segment, about the x axis.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stability_factor_x",
                "Stability factor φ_x of the axially compressed member in the plane of bending (G-2302).",
                symbol="φ_x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "slenderness_x",
                "Slenderness λ_x of the member in the plane of bending.",
                symbol="λ_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus_1x",
                "Gross section modulus about the x axis for the most compressed fibre in the plane of bending.",
                unit="mm**3",
                symbol="W_1x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel for the grade and thickness, for example 215 MPa for Q235 and "
                "305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=150.0,
                soft_max=500.0,
                range_reason="Design strengths of the grades in GB 50017 (Q235 to Q460) lie in this range.",
            ),
            Param(
                "beta_mx",
                "Equivalent moment factor β_mx. Without transverse load: 0.6 + 0.4·M_2/M_1 (M_1 the larger end "
                "moment, ratio positive for single curvature). With transverse load it depends on N/N_cr.",
                symbol="β_mx",
                default=1.0,
                default_reason="uniform moment, the most severe case; smaller values need the moment diagram",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "gamma_x",
                "Section plasticity factor about the x axis. Use 1.0 for grades S4 and S5 and for members that "
                "need a fatigue check.",
                symbol="γ_x",
                default=1.05,
                default_reason="I and box sections of grade S1 to S3 bent about the x axis (table 8.1.1)",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value GB 50017 gives for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Sum of the axial and bending terms; at most 1.0 to pass.", "1"),
            Output("axial_term", "N/(φ_x·A·f).", "1", intermediate=True),
            Output("bending_term", "β_mx·M_x/(γ_x·W_1x·(1 − 0.8·N/N'_Ex)·f).", "1", intermediate=True),
            Output("euler_force", "N'_Ex = π²·E·A/(1.1·λ_x²).", "kN", "N'_Ex", intermediate=True),
        ),
        formulas=(
            "N/(φ_x·A·f) + β_mx·M_x/(γ_x·W_1x·(1 − 0.8·N/N'_Ex)·f) ≤ 1.0",
            "N'_Ex = π²·E·A/(1.1·λ_x²)",
        ),
        assumptions=("Solid-web member of doubly symmetric section, bent in a plane of symmetry about the x axis.",),
        limitations=(
            "Stability out of the plane of bending (the second formula of clause 8.2.1) is a separate check.",
            "Singly symmetric sections with the larger flange in compression need an extra check of the tension side.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4201", "mechanical/G-2302", "mechanical/G-3205", "mechanical/G-4001"),
        formula=_formula,
    )
)
