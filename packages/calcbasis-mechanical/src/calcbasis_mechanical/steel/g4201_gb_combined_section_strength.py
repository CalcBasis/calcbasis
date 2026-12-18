"""mechanical/G-4201 — section strength under axial force and bending, GB 50017 clause 8.1.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4201"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.1.1 and table 8.1.1",
    note="Section strength of members in tension or compression with bending, N/A_n ± M_x/(γ_x·W_nx) ± M_y/(γ_y·W_ny) ≤ f, with the section plasticity factors of table 8.1.1. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    my, wy = v["moment_y"], v["net_section_modulus_y"]
    if (my is None) != (wy is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: moment_y and net_section_modulus_y go together; one was given without the other.",
            hint="Give both for biaxial bending, or neither.",
        )
    axial = v["axial_force"] * 1000.0 / v["net_area"]
    bending_x = v["moment_x"] * 1.0e6 / (v["gamma_x"] * v["net_section_modulus_x"])
    stress = axial + bending_x
    out = {"axial_stress": axial, "bending_stress_x": bending_x}
    if my is not None:
        out["bending_stress_y"] = my * 1.0e6 / (v["gamma_y"] * wy)
        stress += out["bending_stress_y"]
    out["stress"] = stress
    out["utilization"] = stress / v["design_strength"]
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The section strength is exceeded: utilization {out['utilization']:.2f}.")
    return out


def _gamma(name, symbol, default, reason, description):
    return Param(name, description, symbol=symbol, default=default, default_reason=reason, hard_min=1.0, hard_max=1.2)


register(
    Calculation(
        id=CALC_ID,
        name="Section strength under axial force and bending (GB 50017 8.1.1)",
        version="1.0.0",
        summary=(
            "Section strength check of a steel member in tension or compression with bending by GB 50017 "
            "clause 8.1.1: N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) ≤ f at the most stressed fibre, with the "
            "section plasticity factors of table 8.1.1 (1.05 and 1.2 for I sections, 1.05 for box sections, "
            "1.0 for grades S4 and S5 and for members that need a fatigue check)."
        ),
        keywords=(
            "GB 50017",
            "beam-column section strength",
            "tension and bending",
            "compression and bending",
            "plasticity factor",
            "国标",
            "压弯构件",
            "拉弯构件",
            "截面强度",
            "压弯强度",
            "截面塑性发展系数",
        ),
        inputs=(
            Param(
                "axial_force",
                "Design axial force, tension or compression, as a magnitude.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
            ),
            Param(
                "net_area",
                "Net cross-sectional area.",
                unit="mm**2",
                symbol="A_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_x",
                "Design bending moment about the x axis, as a magnitude.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "net_section_modulus_x",
                "Net section modulus about the x axis at the fibre checked.",
                unit="mm**3",
                symbol="W_nx",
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
            _gamma(
                "gamma_x",
                "γ_x",
                1.05,
                "I and box sections of grade S1 to S3 bent about the x axis (table 8.1.1)",
                "Section plasticity factor about the x axis. Use 1.0 for grades S4 and S5 and for members that "
                "need a fatigue check.",
            ),
            Param(
                "moment_y",
                "Design bending moment about the y axis. Optional, with net_section_modulus_y.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "net_section_modulus_y",
                "Net section modulus about the y axis. Needed with moment_y.",
                unit="mm**3",
                symbol="W_ny",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _gamma(
                "gamma_y",
                "γ_y",
                1.2,
                "I sections of grade S1 to S3 bent about the y axis (table 8.1.1); box sections use 1.05",
                "Section plasticity factor about the y axis: 1.2 for I sections, 1.05 for box sections, 1.0 for "
                "grades S4 and S5 and for members that need a fatigue check.",
            ),
        ),
        outputs=(
            Output("utilization", "Combined stress over the design strength.", "1"),
            Output("stress", "N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny).", "MPa", "σ"),
            Output("axial_stress", "N/A_n.", "MPa", intermediate=True),
            Output("bending_stress_x", "M_x/(γ_x·W_nx).", "MPa", intermediate=True),
            Output("bending_stress_y", "M_y/(γ_y·W_ny) (when given).", "MPa", intermediate=True),
        ),
        formulas=(
            "σ = N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) ≤ f",
            "I section, grade S1 to S3: γ_x = 1.05, γ_y = 1.2;   box section: γ_x = γ_y = 1.05",
        ),
        assumptions=(
            "The terms are added as magnitudes, which is the most stressed fibre of a doubly symmetric section.",
        ),
        limitations=(
            "Circular tubes use the resultant moment with their own formula in the same clause.",
            "Section strength only: members in compression also need the stability checks of clause 8.2 (G-4202).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4202", "mechanical/G-3201", "mechanical/G-2301", "mechanical/G-1405"),
        formula=_formula,
    )
)
