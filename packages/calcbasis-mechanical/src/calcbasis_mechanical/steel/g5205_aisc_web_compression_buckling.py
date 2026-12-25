"""mechanical/G-5205 — web compression buckling under opposed concentrated forces, AISC 360 section J10.5."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish
from .g5203_aisc_web_local_crippling import E_PARAM, QF_PARAM

CALC_ID = "mechanical/G-5205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_5 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter J, section J10.5 (web "
    "compression buckling)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.5, equation J10-8",
    note="R_n = 24·t_w³·√(E·F_yw)/h·Q_f for a pair of compressive concentrated forces applied at both "
    "flanges at the same location; φ = 0.90, Ω = 1.67. R_n is halved when the pair is closer to the "
    "member end than d/2. Q_f = 1.0 for wide-flange sections, channels, box sections and HSS with the "
    "connecting surface in tension. Method cited; text not reproduced. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    tw, h = v["web_thickness"], v["web_clear_depth"]
    end_factor = 0.5 if v["end_distance"] < v["depth"] / 2.0 else 1.0
    rn = 24.0 * tw**3 * math.sqrt(v["elastic_modulus"] * v["web_yield_strength"]) / h * v["chord_stress_factor"]
    out = {"nominal_strength": end_factor * rn / 1000.0, "end_factor": end_factor, "web_slenderness": h / tw}
    if end_factor < 1.0:
        ctx.warn("near_member_end", "The forces are closer to the member end than d/2: R_n is halved.")
    return finish(out, v, ctx, 0.90, 1.67)


register(
    Calculation(
        id=CALC_ID,
        name="Web compression buckling under opposed concentrated forces (AISC 360 J10.5)",
        version="1.1.0",
        summary=(
            "Strength of an unstiffened web squeezed between a pair of compressive concentrated forces "
            "applied at both flanges at the same location, by AISC 360 section J10.5: "
            "R_n = 24·t_w³·√(E·F_yw)/h·Q_f, halved within d/2 of the member end. φ = 0.90 and Ω = 1.67."
        ),
        keywords=(
            "AISC 360 J10.5",
            "web compression buckling",
            "opposed compressive forces on both flanges",
            "column web between beam compression flanges",
            "24 tw cubed",
            "LRFD",
            "ASD",
            "美标",
            "腹板受压屈曲",
            "两侧对压",
            "柱腹板",
        ),
        inputs=(
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_clear_depth",
                "Clear distance between flanges less the fillets for a rolled shape; for a built-up shape the "
                "clear distance between flanges (welded) or between lines of fasteners.",
                unit="mm",
                symbol="h",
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
                "Distance from the member end to the pair of forces.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            Param("depth", "Full nominal depth of the member.", unit="mm", symbol="d", **_POS),
            BASIS,
            E_PARAM,
            QF_PARAM,
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal strength, after any reduction near the member end.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("end_factor", "0.5 when the forces are within d/2 of the member end, otherwise 1.", "1"),
            Output("web_slenderness", "h/t_w.", "1", "h/t_w", intermediate=True),
        ),
        formulas=(
            "R_n = 24·t_w³·√(E·F_yw)/h·Q_f",
            "R_n is halved when x < d/2",
            "R_c = 0.90·R_n (LRFD) or R_n/1.67 (ASD)",
        ),
        assumptions=(
            "Two compressive forces act on opposite flanges at the same location, as where beams frame into "
            "both flanges of a column with moment connections.",
        ),
        limitations=(
            "Web local yielding (G-5202) and web local crippling (G-5203) must be checked as well.",
            "Q_f for HSS in compression (section K1.3) is an input and is not calculated.",
            "The design of stiffeners or doubler plates is not covered.",
        ),
        sources=(AISC_J10_5,),
        related=("mechanical/G-5202", "mechanical/G-5203", "mechanical/G-5204"),
        formula=_formula,
    )
)
