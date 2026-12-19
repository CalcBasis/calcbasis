"""mechanical/G-4205 — GB 50017 stability of beam-columns bent about both principal axes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4205"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_PHI = {"hard_min": 0.0, "hard_min_exclusive": True, "hard_max": 1.0}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.5, expressions (8.2.5-1) to (8.2.5-3), with η of 8.2.1",
    note="Stability of doubly symmetric solid-web I-section and box beam-columns with moments in both "
    "principal planes: two linear interaction expressions, each with the amplified in-plane term about "
    "one axis, 1/(1 − 0.8·N/N'_E), and the lateral-torsional term η·β_t·M/(φ_b·W·f) about the other; "
    "N'_E = π²·E·A/(1.1·λ²); η = 0.7 for closed sections and 1.0 otherwise. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def euler_parameter(elastic_modulus: float, area: float, slenderness: float) -> float:
    """N'_E = π²·E·A/(1.1·λ²), in N."""
    return math.pi**2 * elastic_modulus * area / (1.1 * slenderness**2)


def _formula(v, ctx):
    eta = 1.0 if v["section"] == "open" else 0.7
    f, area, e_mod = v["design_strength"], v["area"], v["elastic_modulus"]
    force = v["axial_force"] * 1e3
    m_x, m_y = v["moment_x"] * 1e6, v["moment_y"] * 1e6
    n_ex = euler_parameter(e_mod, area, v["slenderness_x"])
    n_ey = euler_parameter(e_mod, area, v["slenderness_y"])
    amp_x, amp_y = 1.0 - 0.8 * force / n_ex, 1.0 - 0.8 * force / n_ey
    if amp_x <= 0.0 or amp_y <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The axial force reaches 1.25 times the Euler parameter N'_E about one axis; the member is too slender.",
            hint="Reduce the slenderness or the axial force.",
        )
    in_x = v["beta_mx"] * m_x / (v["gamma_x"] * v["section_modulus_x"] * amp_x * f)
    in_y = v["beta_my"] * m_y / (v["gamma_y"] * v["section_modulus_y"] * amp_y * f)
    lt_x = eta * v["beta_tx"] * m_x / (v["beam_stability_factor_x"] * v["section_modulus_x"] * f)
    lt_y = eta * v["beta_ty"] * m_y / (v["beam_stability_factor_y"] * v["section_modulus_y"] * f)
    first = force / (v["stability_factor_x"] * area * f) + in_x + lt_y
    second = force / (v["stability_factor_y"] * area * f) + lt_x + in_y
    out = {
        "utilization_x": first,
        "utilization_y": second,
        "utilization": max(first, second),
        "euler_parameter_x": n_ex * 1e-3,
        "euler_parameter_y": n_ey * 1e-3,
        "eta": eta,
    }
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The biaxial stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Biaxial beam-column stability, I and box sections (GB 50017)",
        version="1.0.0",
        summary=(
            "Stability of a doubly symmetric solid-web I-section or box member under axial compression with "
            "bending about both principal axes, GB 50017 clause 8.2.5: the two interaction expressions "
            "(8.2.5-1) and (8.2.5-2) and the larger of the two."
        ),
        keywords=(
            "GB 50017 biaxial bending compression stability",
            "beam-column both axes",
            "biaxial beam-column interaction",
            "box column biaxial bending",
            "双向压弯构件稳定",
            "双向弯曲压弯构件",
            "两个主平面弯矩",
            "压弯构件整体稳定",
        ),
        inputs=(
            Param("axial_force", "Design axial compression.", unit="kN", symbol="N", **_POS),
            Param(
                "moment_x",
                "Largest design moment about the strong axis x within the segment.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "moment_y",
                "Largest design moment about the weak axis y within the segment.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
            ),
            Param("area", "Gross area.", unit="mm**2", symbol="A", **_POS),
            Param("section_modulus_x", "Gross section modulus about x.", unit="mm**3", symbol="W_x", **_POS),
            Param("section_modulus_y", "Gross section modulus about y.", unit="mm**3", symbol="W_y", **_POS),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", **_POS),
            Param("slenderness_x", "Slenderness about x, for N'_Ex.", symbol="λ_x", **_POS),
            Param("slenderness_y", "Slenderness about y, for N'_Ey.", symbol="λ_y", **_POS),
            Param("stability_factor_x", "Column stability factor about x (G-2302).", symbol="φ_x", **_PHI),
            Param("stability_factor_y", "Column stability factor about y (G-2302).", symbol="φ_y", **_PHI),
            Param(
                "beam_stability_factor_x",
                "Beam stability factor φ_bx for uniform bending (G-3205); 1.0 for closed sections.",
                symbol="φ_bx",
                **_PHI,
            ),
            Param(
                "beam_stability_factor_y",
                "φ_by; the standard allows 1.0 for I-sections and requires 1.0 for closed sections.",
                symbol="φ_by",
                default=1.0,
                default_reason="GB 50017 clause 8.2.5 allows φ_by = 1.0.",
                **_PHI,
            ),
            Param("beta_mx", "In-plane equivalent moment factor for M_x (G-4204).", symbol="β_mx", **_POS),
            Param("beta_my", "In-plane equivalent moment factor for M_y (G-4204).", symbol="β_my", **_POS),
            Param("beta_tx", "Out-of-plane equivalent moment factor for M_x (G-4204).", symbol="β_tx", **_POS),
            Param("beta_ty", "Out-of-plane equivalent moment factor for M_y (G-4204).", symbol="β_ty", **_POS),
            Param(
                "gamma_x",
                "Plasticity factor γ_x of the section (1.05 for I and box sections of grade S3 or better, otherwise 1.0).",
                symbol="γ_x",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "gamma_y",
                "Plasticity factor γ_y (1.2 for an I-section about its weak axis and 1.05 for a box, grade S3 or better; otherwise 1.0).",
                symbol="γ_y",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "section", "open (I or H, η = 1.0) or closed (box, η = 0.7).", kind="choice", choices=("open", "closed")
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
            Output("utilization", "The larger of the two expressions; not more than 1.0.", "1", "U"),
            Output("utilization_x", "Left side of (8.2.5-1): in-plane about x, lateral term about y.", "1", "U_1"),
            Output("utilization_y", "Left side of (8.2.5-2): in-plane about y, lateral term about x.", "1", "U_2"),
            Output("euler_parameter_x", "N'_Ex.", "kN", "N'_Ex", intermediate=True),
            Output("euler_parameter_y", "N'_Ey.", "kN", "N'_Ey", intermediate=True),
            Output("eta", "Section influence factor.", "1", "η", intermediate=True),
        ),
        formulas=(
            "N/(φ_x·A·f) + β_mx·M_x/(γ_x·W_x·(1 − 0.8·N/N'_Ex)·f) + η·β_ty·M_y/(φ_by·W_y·f) ≤ 1.0",
            "N/(φ_y·A·f) + η·β_tx·M_x/(φ_bx·W_x·f) + β_my·M_y/(γ_y·W_y·(1 − 0.8·N/N'_Ey)·f) ≤ 1.0",
            "N'_Ex = π²·E·A/(1.1·λ_x²), N'_Ey = π²·E·A/(1.1·λ_y²)",
            "η = 0.7 for closed sections, 1.0 otherwise",
        ),
        assumptions=(
            "Moments are entered as positive sizes; the expressions add all three terms.",
            "The plasticity factors are inputs; their values in the descriptions are those of the earlier "
            "GB 50017 calculations in this catalog (G-4201).",
        ),
        limitations=(
            "Doubly symmetric solid-web I and box sections only; round tubes use G-4206.",
            "The section strength check (G-4201) and local stability are separate.",
        ),
        sources=(GB_50017,),
        related=(
            "mechanical/G-4202",
            "mechanical/G-4203",
            "mechanical/G-4204",
            "mechanical/G-4206",
            "mechanical/G-2302",
        ),
        formula=_formula,
    )
)
