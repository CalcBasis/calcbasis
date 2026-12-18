"""mechanical/G-3201 — bending strength of a beam section with plasticity factors, GB 50017 clause 6.1.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3201"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.1.1, 6.1.2 and table 8.1.1",
    note="Bending strength M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) ≤ f with the section plasticity factors γ_x, γ_y "
    "(1.05 and 1.2 for I sections, 1.05 for box sections, 1.0 for grades S4 and S5 and for members needing a "
    "fatigue check). Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    mx, wx, my, wy = v["moment_x"], v["net_section_modulus_x"], v["moment_y"], v["net_section_modulus_y"]
    if (my is None) != (wy is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: moment_y and net_section_modulus_y go together; one was given without the other.",
            hint="Give both for biaxial bending, or neither for bending about the x axis only.",
        )
    stress_x = mx * 1.0e6 / (v["gamma_x"] * wx)
    stress = stress_x
    out = {"stress_x": stress_x}
    if my is not None:
        out["stress_y"] = my * 1.0e6 / (v["gamma_y"] * wy)
        stress += out["stress_y"]
    out["stress"] = stress
    out["utilization"] = stress / v["design_strength"]
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The bending strength is exceeded: utilization {out['utilization']:.2f}.")
    return out


def _gamma(name: str, symbol: str, default: float, reason: str, description: str) -> Param:
    return Param(name, description, symbol=symbol, default=default, default_reason=reason, hard_min=1.0, hard_max=1.2)


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength with plasticity factors γx, γy (GB 50017)",
        version="1.0.0",
        summary=(
            "Bending strength check of a solid-web steel beam section by GB 50017 clause 6.1.1: the stress "
            "M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) against the design strength f, with the section plasticity factors "
            "γ_x and γ_y of table 8.1.1. For I sections γ_x = 1.05 and γ_y = 1.2; for box sections both are "
            "1.05. Sections of width-to-thickness grade S4 or S5 and members that need a fatigue check use 1.0."
        ),
        keywords=(
            "GB 50017",
            "bending strength",
            "plasticity factor",
            "gamma x",
            "beam section strength",
            "biaxial bending",
            "国标",
            "受弯强度",
            "抗弯强度",
            "截面塑性发展系数",
            "梁强度",
            "双向受弯",
        ),
        inputs=(
            Param(
                "moment_x",
                "Design bending moment about the x axis (the strong axis of an I section).",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_section_modulus_x",
                "Net section modulus about the x axis (for grade S5, of the effective section).",
                unit="mm**3",
                symbol="W_nx",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel in bending for the grade and thickness, for example 215 MPa "
                "for Q235 and 305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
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
                hard_min_exclusive=True,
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
            Output("utilization", "Bending stress over the design strength.", "1"),
            Output("stress", "Bending stress M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny).", "MPa", "σ"),
            Output("stress_x", "Part from bending about the x axis.", "MPa", intermediate=True),
            Output("stress_y", "Part from bending about the y axis (when given).", "MPa", intermediate=True),
        ),
        formulas=(
            "σ = M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) ≤ f",
            "I section, grade S1 to S3: γ_x = 1.05, γ_y = 1.2;   box section: γ_x = γ_y = 1.05",
            "grade S4 or S5, or a member needing a fatigue check: γ_x = γ_y = 1.0",
        ),
        assumptions=("Solid-web member in bending in its principal planes, without axial force.",),
        limitations=(
            "Strength of the section only: shear (6.1.3), local compression (6.1.4), combined stress (6.1.5) and "
            "overall stability (6.2) are separate checks.",
            "Other shapes have other γ values in table 8.1.1, for example 1.15 for circular tubes.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3205", "mechanical/G-1405", "mechanical/G-1201"),
        formula=_formula,
    )
)
