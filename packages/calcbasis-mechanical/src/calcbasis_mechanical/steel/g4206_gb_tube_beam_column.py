"""mechanical/G-4206 — GB 50017 stability of round-tube beam-columns bent in two directions."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4206"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.4, expressions (8.2.4-1) to (8.2.4-6); γ_m from 8.1.1",
    note="Overall stability of a round tube under compression and bending in two directions, without large "
    "transverse loads or concentrated moments within the length: N/(φ·A·f) + β·M/(γ_m·W·(1 − 0.8·N/N'_Ex)·f) "
    "≤ 1.0 with M the larger resultant end moment, β = β_x·β_y, β_x = 1 − 0.35·√(N/N_E) + "
    "0.35·√(N/N_E)·(M_2x/M_1x) and likewise β_y, N_E = π²·E·A/λ² for the largest slenderness. N'_Ex is taken "
    "as N_E/1.1, the parameter of expression (8.2.1-2) for the same slenderness. γ_m = 1.15 for tubes of "
    "grade S3 or better and 1.0 otherwise. Method cited; text not reproduced. Checked against a public "
    "online copy of the text of GB 50017-2017 on 2026-12-19.",
)

GAMMA = {"s3_or_better": 1.15, "below_s3": 1.0}


def moment_ratio(end_a: float, end_b: float) -> float:
    """M_2/M_1 with |M_1| ≥ |M_2|: positive for single curvature. 1 when both ends are zero."""
    large, small = (end_a, end_b) if abs(end_a) >= abs(end_b) else (end_b, end_a)
    return 1.0 if large == 0.0 else small / large


def direction_factor(load_ratio: float, ratio: float) -> float:
    """β_x or β_y of (8.2.4-4), (8.2.4-5); load_ratio = N/N_E."""
    root = math.sqrt(load_ratio)
    return 1.0 - 0.35 * root + 0.35 * root * ratio


def _formula(v, ctx):
    f, area, lam = v["design_strength"], v["area"], v["slenderness"]
    force = v["axial_force"] * 1e3
    n_e = math.pi**2 * v["elastic_modulus"] * area / lam**2
    amp = 1.0 - 0.8 * force / (n_e / 1.1)
    if amp <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The axial force reaches 1.25 times N'_Ex; the tube is too slender for this force.",
            hint="Reduce the slenderness or the axial force.",
        )
    xa, xb, ya, yb = v["moment_x_a"], v["moment_x_b"], v["moment_y_a"], v["moment_y_b"]
    moment = max(math.hypot(xa, ya), math.hypot(xb, yb))
    beta_x = direction_factor(force / n_e, moment_ratio(xa, xb))
    beta_y = direction_factor(force / n_e, moment_ratio(ya, yb))
    beta = beta_x * beta_y
    gamma = GAMMA[v["section_grade"]]
    axial_term = force / (v["stability_factor"] * area * f)
    bending_term = beta * moment * 1e6 / (gamma * v["section_modulus"] * amp * f)
    out = {
        "utilization": axial_term + bending_term,
        "axial_term": axial_term,
        "bending_term": bending_term,
        "design_moment": moment,
        "beta": beta,
        "beta_x": beta_x,
        "beta_y": beta_y,
        "euler_force": n_e * 1e-3,
    }
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round-tube beam-column stability with biaxial bending (GB 50017)",
        version="1.0.0",
        summary=(
            "Overall stability of a round tube under axial compression with end moments about two axes, "
            "GB 50017 clause 8.2.4: resultant end moment, the equivalent moment factor β = β_x·β_y from the "
            "end-moment ratios in each direction, and the interaction check."
        ),
        keywords=(
            "GB 50017 circular tube beam-column",
            "round tube biaxial bending compression",
            "CHS column stability moments",
            "pipe column biaxial",
            "圆管压弯构件稳定",
            "双向压弯圆管",
            "圆管柱整体稳定",
            "等效弯矩系数",
        ),
        inputs=(
            Param("axial_force", "Design axial compression.", unit="kN", symbol="N", **_POS),
            Param("moment_x_a", "Moment about x at end A, with sign.", unit="kN*m", symbol="M_xA"),
            Param(
                "moment_x_b",
                "Moment about x at end B; same sign as at A when the member has no point of contraflexure in that plane.",
                unit="kN*m",
                symbol="M_xB",
            ),
            Param(
                "moment_y_a",
                "Moment about y at end A, with sign.",
                unit="kN*m",
                symbol="M_yA",
                default=0.0,
                default_reason="0 for bending in one plane only.",
            ),
            Param(
                "moment_y_b",
                "Moment about y at end B, same sign rule.",
                unit="kN*m",
                symbol="M_yB",
                default=0.0,
                default_reason="0 for bending in one plane only.",
            ),
            Param("area", "Gross area of the tube.", unit="mm**2", symbol="A", **_POS),
            Param("section_modulus", "Gross section modulus of the tube.", unit="mm**3", symbol="W", **_POS),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", **_POS),
            Param("slenderness", "Largest slenderness of the member.", symbol="λ", **_POS),
            Param(
                "stability_factor",
                "Column stability factor φ for that slenderness (G-2302).",
                symbol="φ",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "section_grade",
                "s3_or_better (γ_m = 1.15) or below_s3 (γ_m = 1.0); also use below_s3 when fatigue is checked.",
                kind="choice",
                choices=tuple(GAMMA),
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Left side of (8.2.4-1); not more than 1.0.", "1", "U"),
            Output("design_moment", "Larger resultant end moment.", "kN*m", "M"),
            Output("beta", "Equivalent moment factor β = β_x·β_y.", "1", "β"),
            Output("axial_term", "N/(φ·A·f).", "1", "U_N", intermediate=True),
            Output("bending_term", "Bending part of the check.", "1", "U_M", intermediate=True),
            Output("beta_x", "Factor for bending about x.", "1", "β_x", intermediate=True),
            Output("beta_y", "Factor for bending about y.", "1", "β_y", intermediate=True),
            Output("euler_force", "Euler force for the largest slenderness.", "kN", "N_E", intermediate=True),
        ),
        formulas=(
            "N/(φ·A·f) + β·M/(γ_m·W·(1 − 0.8·N/N'_Ex)·f) ≤ 1.0",
            "M = max(√(M_xA² + M_yA²), √(M_xB² + M_yB²))",
            "β = β_x·β_y",
            "β_x = 1 − 0.35·√(N/N_E) + 0.35·√(N/N_E)·(M_2x/M_1x), and the same for β_y",
            "N_E = π²·E·A/λ², N'_Ex = N_E/1.1",
        ),
        assumptions=(
            "In each direction M_1 is the end moment larger in size and M_2 the other; the ratio is positive "
            "without a point of contraflexure and negative with one.",
            "A direction with no end moments has ratio 1, so its factor is 1; this is the plane-bending case "
            "the commentary describes.",
        ),
        limitations=(
            "No large transverse force or concentrated moment within the member length.",
            "The section strength check (G-4201) and the diameter-to-thickness limits are separate.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4205", "mechanical/G-4202", "mechanical/G-2302", "mechanical/G-4201"),
        formula=_formula,
    )
)
