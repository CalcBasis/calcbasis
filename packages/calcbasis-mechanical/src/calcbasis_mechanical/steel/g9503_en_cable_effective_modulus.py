"""mechanical/G-9503 — Ernst effective modulus of a sagging cable to EN 1993-1-11 5.4.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9503"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_11 = Source(
    title="EN 1993-1-11:2006 Eurocode 3 — Design of structures with tension components",
    publisher="CEN",
    license_status="method_cited",
    section="5.4.2 (5.1); 2.3.1, Table 2.2",
    note="E_t = E/(1 + (w·l)²·E/(12·σ³)) with l the horizontal span, σ the cable stress and w the unit weight "
    "of Table 2.2: 830×10⁻⁷ N/mm³ for spiral strand and fully locked ropes, 930×10⁻⁷ N/mm³ for strand ropes.",
)
ERNST_SECANT = Source(
    title="Secant form of the Ernst modulus between two stress levels",
    license_status="own_derivation",
    note="E_s = E/(1 + (w·l)²·(σ1 + σ2)·E/(24·σ1²·σ2²)): the standard secant counterpart of (5.1), given only "
    "when a second stress is entered. It reduces to (5.1) when σ1 = σ2.",
)
UNIT_WEIGHT = {"spiral_or_locked": 830e-7, "strand_rope": 930e-7}


def tangent_modulus(e: float, w: float, span: float, stress: float) -> float:
    """EN 1993-1-11 (5.1); N, mm units."""
    return e / (1.0 + (w * span) ** 2 * e / (12.0 * stress**3))


def _formula(v, ctx):
    e = v["elastic_modulus"]
    span = v["span"] * 1000.0
    w = v.get("unit_weight")
    w = w * 1e-6 if w is not None else UNIT_WEIGHT[v["rope_type"]]  # kN/m³ → N/mm³
    sigma = v["stress"]
    et = tangent_modulus(e, w, span, sigma)
    ratio = et / e
    if ratio < 0.8:
        ctx.warn(
            "large_sag_effect",
            f"E_t is only {ratio:.0%} of E. The cable is slack enough that a full nonlinear cable analysis "
            "is more reliable than a linear one with E_t.",
        )
    secant = None
    sigma2 = v.get("second_stress")
    if sigma2 is not None:
        secant = e / (1.0 + (w * span) ** 2 * (sigma + sigma2) * e / (24.0 * sigma**2 * sigma2**2))
    return {
        "tangent_modulus": et,
        "modulus_ratio": ratio,
        "secant_modulus": secant,
        "sag_term": (w * span) ** 2 * e / (12.0 * sigma**3),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cable effective modulus (Ernst, EN 1993-1-11)",
        version="1.0.0",
        summary=(
            "Effective modulus of elasticity of a stay cable that sags under its own weight, by the Ernst "
            "formula of EN 1993-1-11 5.4.2. Use it to model a stay as a straight bar in a linear analysis. "
            "Optionally gives the secant modulus between two stress levels."
        ),
        keywords=(
            "Ernst formula",
            "effective modulus cable",
            "stay cable sag stiffness",
            "equivalent modulus",
            "EN 1993-1-11",
            "斜拉索等效弹性模量",
            "Ernst 公式",
            "拉索垂度刚度",
        ),
        inputs=(
            Param("elastic_modulus", "Modulus of elasticity of the cable.", unit="MPa", symbol="E", **_POS),
            Param("span", "Horizontal span of the cable.", unit="m", symbol="l", **_POS),
            Param("stress", "Stress in the cable.", unit="MPa", symbol="σ", **_POS),
            Param(
                "rope_type",
                "spiral_or_locked (830×10⁻⁷ N/mm³) or strand_rope (930×10⁻⁷ N/mm³), Table 2.2.",
                kind="choice",
                choices=tuple(UNIT_WEIGHT),
                required=False,
                default="spiral_or_locked",
                default_reason="Stay cables are usually spiral strand or fully locked ropes.",
            ),
            Param(
                "unit_weight",
                "Weight per unit volume of metallic area, overriding rope_type (e.g. to include sheathing).",
                unit="kN/m**3",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "second_stress",
                "A second stress level, for the secant modulus between the two.",
                unit="MPa",
                symbol="σ_2",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("tangent_modulus", "Effective (tangent) modulus.", "MPa", "E_t"),
            Output("modulus_ratio", "E_t/E.", "1", "E_t/E"),
            Output("secant_modulus", "Secant modulus between the two stresses.", "MPa", "E_s"),
            Output("sag_term", "Sag term (w·l)²·E/(12·σ³).", "1", "β", intermediate=True),
        ),
        formulas=(
            "E_t = E/(1 + (w·l)²·E/(12·σ³))",
            "E_s = E/(1 + (w·l)²·(σ1 + σ2)·E/(24·σ1²·σ2²))",
        ),
        assumptions=(
            "w is the weight per unit volume of the metallic section, so w·A_m is the weight per unit length.",
        ),
        limitations=("The formula assumes a shallow parabolic sag; for slack cables use a nonlinear cable analysis.",),
        sources=(EN_1993_1_11, ERNST_SECANT),
        related=("mechanical/G-9501", "mechanical/G-9502", "mechanical/G-9504"),
        formula=_formula,
    )
)
