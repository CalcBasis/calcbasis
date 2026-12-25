"""mechanical/G-5203 — web local crippling under a compressive concentrated force, AISC 360 section J10.3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish

CALC_ID = "mechanical/G-5203"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter J, section J10.3 (web "
    "local crippling)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.3, equations J10-4, J10-5a and J10-5b",
    note="Force at d/2 or more from the member end: R_n = 0.80·t_w²·[1 + "
    "3(l_b/d)(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w)·Q_f. Closer than d/2: the factor is 0.40, and for l_b/d > "
    "0.2 the bracket becomes [1 + (4l_b/d − 0.2)(t_w/t_f)^1.5]. φ = 0.75, Ω = 2.00. Q_f = 1.0 for "
    "wide-flange sections, channels, box sections and HSS with the connecting surface in tension. "
    "Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, "
    "as revised in January 2025) on 2026-12-25.",
)

E_PARAM = Param(
    "elastic_modulus",
    "Modulus of elasticity of steel.",
    unit="MPa",
    symbol="E",
    default=199947.96,
    default_reason="29,000 ksi, the value AISC 360 states for steel",
    **_POS,
)

QF_PARAM = Param(
    "chord_stress_factor",
    "Q_f: 1.0 for wide-flange sections, channels, box sections and HSS with the loaded face in tension. For "
    "other HSS it comes from AISC 360 section K1.3, which is not built in.",
    symbol="Q_f",
    default=1.0,
    default_reason="the value AISC 360 gives for wide-flange sections",
    hard_max=1.0,
    **_POS,
)


def crippling(tw, tf, d, lb, fyw, e, end_distance, qf=1.0):
    """(R_n in N, coefficient 0.80 or 0.40, bracket term)."""
    thin = (tw / tf) ** 1.5
    if end_distance >= d / 2.0:
        coeff, bracket = 0.80, 1.0 + 3.0 * (lb / d) * thin
    elif lb / d <= 0.2:
        coeff, bracket = 0.40, 1.0 + 3.0 * (lb / d) * thin
    else:
        coeff, bracket = 0.40, 1.0 + (4.0 * lb / d - 0.2) * thin
    return coeff * tw**2 * bracket * math.sqrt(e * fyw * tf / tw) * qf, coeff, bracket


def _formula(v, ctx):
    rn, coeff, bracket = crippling(
        v["web_thickness"],
        v["flange_thickness"],
        v["depth"],
        v["bearing_length"],
        v["web_yield_strength"],
        v["elastic_modulus"],
        v["end_distance"],
        v["chord_stress_factor"],
    )
    out = {
        "nominal_strength": rn / 1000.0,
        "coefficient": coeff,
        "bearing_term": bracket,
        "bearing_ratio": v["bearing_length"] / v["depth"],
    }
    return finish(out, v, ctx, 0.75, 2.00)


register(
    Calculation(
        id=CALC_ID,
        name="Web local crippling under a compressive concentrated force (AISC 360 J10.3)",
        version="1.1.0",
        summary=(
            "Strength of an unstiffened web against local crippling under a compressive concentrated force, by "
            "AISC 360 section J10.3. The strength depends on the web and flange thicknesses, the bearing "
            "length relative to the member depth, and whether the force is within half the depth of the "
            "member end. φ = 0.75 and Ω = 2.00."
        ),
        keywords=(
            "AISC 360 J10.3",
            "web local crippling",
            "web crippling",
            "compressive concentrated force on web",
            "beam end bearing",
            "bearing length over depth",
            "LRFD",
            "ASD",
            "美标",
            "腹板局部压屈",
            "腹板压皱",
            "集中压力",
            "支承长度",
        ),
        inputs=(
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("flange_thickness", "Thickness of the loaded flange.", unit="mm", symbol="t_f", **_POS),
            Param("depth", "Full nominal depth of the member.", unit="mm", symbol="d", **_POS),
            Param(
                "bearing_length",
                "Length over which the force bears on the flange, measured along the member.",
                unit="mm",
                symbol="l_b",
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Specified minimum yield stress of the web. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_yw",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "end_distance",
                "Distance from the member end to the concentrated force.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            BASIS,
            E_PARAM,
            QF_PARAM,
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal strength.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("coefficient", "0.80 at d/2 or more from the member end, 0.40 closer.", "1", "C", intermediate=True),
            Output("bearing_term", "The bracketed term with the bearing length.", "1", "B", intermediate=True),
            Output("bearing_ratio", "l_b/d.", "1", "l_b/d", intermediate=True),
        ),
        formulas=(
            "R_n = C·t_w²·B·√(E·F_yw·t_f/t_w)·Q_f",
            "x ≥ d/2: C = 0.80, B = 1 + 3·(l_b/d)·(t_w/t_f)^1.5",
            "x < d/2 and l_b/d ≤ 0.2: C = 0.40, B = 1 + 3·(l_b/d)·(t_w/t_f)^1.5",
            "x < d/2 and l_b/d > 0.2: C = 0.40, B = 1 + (4·l_b/d − 0.2)·(t_w/t_f)^1.5",
            "R_c = 0.75·R_n (LRFD) or R_n/2.00 (ASD)",
        ),
        assumptions=(
            "The force is compressive and acts normal to the flange of a wide-flange section or similar "
            "built-up shape.",
        ),
        limitations=(
            "Web local yielding (G-5202) must be checked for the same force, and web sidesway buckling "
            "(G-5204) or web compression buckling (G-5205) where they apply.",
            "Q_f for HSS in compression (section K1.3) is an input and is not calculated.",
            "The design of stiffeners or doubler plates is not covered.",
        ),
        sources=(AISC_J10_3,),
        related=("mechanical/G-5202", "mechanical/G-5204", "mechanical/G-5206"),
        formula=_formula,
    )
)
