"""mechanical/G-3204 — overall stability check of beams, GB 50017 clauses 6.2.2 and 6.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3204"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.2.2, 6.2.3",
    note="Overall stability of a beam bent in its major plane, M_x/(φ_b·W_x·f) ≤ 1.0, and of an H or I section "
    "bent in both principal planes, M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) ≤ 1.0. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    f = v["design_strength"]
    major_term = v["moment_x"] * 1.0e6 / (v["beam_stability_factor"] * v["section_modulus_x"] * f)
    minor_term = 0.0
    if v["moment_y"] is not None and v["moment_y"] > 0.0:
        if v["section_modulus_y"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs section_modulus_y when moment_y is given. No result is returned.",
                hint="Give the gross section modulus W_y about the y axis.",
            )
        minor_term = v["moment_y"] * 1.0e6 / (v["gamma_y"] * v["section_modulus_y"] * f)
    out = {"utilization": major_term + minor_term, "major_term": major_term, "minor_term": minor_term}
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The overall stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overall stability check of beams (GB 50017 6.2.2)",
        version="1.0.0",
        summary=(
            "Overall (lateral-torsional) stability check of a steel beam by GB 50017: M_x/(φ_b·W_x·f) ≤ 1.0 for "
            "bending in the major plane (clause 6.2.2) and M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) ≤ 1.0 for an H or I "
            "section bent in both principal planes (clause 6.2.3). The overall stability factor φ_b comes from "
            "appendix C (G-3205)."
        ),
        keywords=(
            "GB 50017",
            "beam overall stability",
            "lateral-torsional buckling",
            "phi b",
            "biaxial bending",
            "国标",
            "梁整体稳定",
            "整体稳定验算",
            "整体稳定系数",
            "双向受弯",
        ),
        inputs=(
            Param(
                "moment_x",
                "Largest design bending moment about the strong (x) axis.",
                unit="kN*m",
                symbol="M_x",
                **_POS,
            ),
            Param(
                "section_modulus_x",
                "Gross section modulus about the x axis for the most compressed fibre.",
                unit="mm**3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "beam_stability_factor",
                "Overall stability factor φ_b of the beam (G-3205), after the correction for values above 0.6.",
                symbol="φ_b",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel for the grade and thickness, for example 215 MPa for Q235 and "
                "305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                soft_min=150.0,
                soft_max=500.0,
                range_reason="Design strengths of the grades in GB 50017 (Q235 to Q460) lie in this range.",
                **_POS,
            ),
            Param(
                "moment_y",
                "Design bending moment about the weak (y) axis. Optional: left out, the beam bends in one plane.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "section_modulus_y",
                "Gross section modulus about the y axis. Needed with moment_y.",
                unit="mm**3",
                symbol="W_y",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_y",
                "Section plasticity factor about the y axis. Use 1.0 for grades S4 and S5.",
                symbol="γ_y",
                default=1.2,
                default_reason="I and H sections of grade S1 to S3 bent about the y axis (table 8.1.1)",
                hard_min=1.0,
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("utilization", "Sum of the two terms; at most 1.0 to pass.", "1"),
            Output("major_term", "M_x/(φ_b·W_x·f).", "1", intermediate=True),
            Output("minor_term", "M_y/(γ_y·W_y·f); zero without M_y.", "1", intermediate=True),
        ),
        formulas=(
            "M_x/(φ_b·W_x·f) ≤ 1.0",
            "H and I sections bent in both principal planes: M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) ≤ 1.0",
        ),
        assumptions=("The beam is restrained against twist at its supports.",),
        limitations=(
            "The check is not needed where a rigid deck is firmly connected to the compression flange and stops "
            "it moving sideways (clause 6.2.1); this calculation does not judge that.",
            "Section strength (G-3201) and shear (G-3202) are separate checks.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3205", "mechanical/G-3201", "mechanical/G-3202"),
        formula=_formula,
    )
)
