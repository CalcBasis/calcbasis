"""mechanical/G-9201 — steel grating: bearing bars as simply supported beams under uniform and concentrated load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9201"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

BEAM = Source(
    title="Simply supported rectangular bars (elementary beam theory)",
    license_status="own_derivation",
    note="Each bearing bar is a simply supported rectangular beam: Z = t·d²/6, I = t·d³/12. Uniform load: "
    "w = q·s per bar, M = w·L²/8, δ = 5·w·L⁴/(384·E·I). Concentrated load at mid-span shared by the bars "
    "inside the load width, n = floor(b/s) + 1 (at least 1): M = P·L/(4·n), δ = P·L³/(48·E·I·n). Load sharing "
    "through cross bars is ignored, which is conservative.",
)


def _formula(v, ctx):
    length = v["span"]
    d, t, s = v["bar_depth"], v["bar_thickness"], v["bar_pitch"]
    if s <= t:
        raise CalcError(
            "invalid_value", "The bar pitch must exceed the bar thickness.", hint="Pitch is centre to centre."
        )
    q = v.get("uniform_load")
    p = v.get("point_load")
    if q is None and p is None:
        raise CalcError("missing_input", "Give a uniform load, a point load or both.", hint="Loads per m² or in kN.")
    e, f = v["elastic_modulus"], v["design_strength"]
    z = t * d**2 / 6.0
    inertia = t * d**3 / 12.0
    out = {"section_modulus": z, "bars_per_metre": 1000.0 / s}
    m_total = 0.0
    defl = 0.0
    if q is not None:
        w = q * 1e-3 * s  # kN/m² × mm → N/mm
        m_total += w * length**2 / 8.0
        defl += 5.0 * w * length**4 / (384.0 * e * inertia)
    shared = None
    if p is not None:
        shared = max(1, math.floor(v["load_width"] / s) + 1)
        m_total += p * 1e3 * length / (4.0 * shared)
        defl += p * 1e3 * length**3 / (48.0 * e * inertia * shared)
        out["bars_sharing"] = shared
    stress = m_total / z
    out.update(
        {
            "bar_moment": m_total / 1e6,
            "bending_stress": stress,
            "stress_ratio": stress / f,
            "deflection": defl,
            "allowable_uniform_load": 8.0 * f * z / (length**2 * s) * 1e3,
            "span_over_deflection": length / defl,
        }
    )
    if stress > f:
        ctx.warn("stress_exceeded", f"The bar stress {stress:.0f} MPa exceeds the design strength {f:.0f} MPa.")
    limits = []
    if v.get("deflection_ratio") is not None:
        limits.append(length / v["deflection_ratio"])
    if v.get("deflection_limit") is not None:
        limits.append(v["deflection_limit"])
    if limits:
        lim = min(limits)
        out["deflection_utilisation"] = defl / lim
        out["uniform_load_for_deflection"] = lim * 384.0 * e * inertia / (5.0 * length**4 * s) * 1e3
        if defl > lim:
            ctx.warn("deflection_exceeded", f"The deflection {defl:.1f} mm exceeds the limit {lim:.1f} mm.")
    if d / t > 20:
        ctx.warn("slender_bar", "d/t above 20: check lateral stability of the bars and the cross-bar spacing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel grating bearing bars: load and deflection",
        version="1.0.0",
        summary=(
            "Bending stress and deflection of the bearing bars of a steel grating panel simply supported on two "
            "sides, under a uniform load, a concentrated load at mid-span spread over a given width, or both, "
            "and the uniform load the panel can carry for strength and for a deflection limit."
        ),
        keywords=(
            "steel grating",
            "bar grating load table",
            "bearing bar",
            "grating deflection",
            "钢格栅板",
            "格栅板 承载",
            "承载扁钢",
            "钢格板 挠度",
        ),
        inputs=(
            Param("span", "Clear span of the bearing bars between supports.", unit="mm", symbol="L", **_POS),
            Param("bar_depth", "Depth of a bearing bar.", unit="mm", symbol="d", **_POS),
            Param("bar_thickness", "Thickness of a bearing bar.", unit="mm", symbol="t", **_POS),
            Param("bar_pitch", "Centre-to-centre spacing of the bearing bars.", unit="mm", symbol="s", **_POS),
            Param("uniform_load", "Uniform load on the panel.", unit="kN/m**2", symbol="q", required=False, **_POS),
            Param("point_load", "Concentrated load at mid-span.", unit="kN", symbol="P", required=False, **_POS),
            Param(
                "load_width",
                "Width across the bars over which the point load is applied.",
                unit="mm",
                symbol="b",
                required=False,
                default=0.0,
                default_reason="A true point load is carried by one bar.",
                hard_min=0.0,
            ),
            Param("design_strength", "Design bending strength of the bar steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=206000.0,
                default_reason="Steel, as in GB 50017 (use 210 000 for EN, 200 000 for stainless).",
                **_POS,
            ),
            Param(
                "deflection_ratio",
                "Deflection limit as a span ratio (200 means L/200).",
                unit="1",
                symbol="L/δ_lim",
                required=False,
                hard_min=1.0,
            ),
            Param("deflection_limit", "Absolute deflection limit.", unit="mm", symbol="δ_lim", required=False, **_POS),
        ),  # fmt: skip
        outputs=(
            Output("bar_moment", "Bending moment in the most loaded bar.", "kN*m", "M"),
            Output("bending_stress", "Bending stress in that bar.", "MPa", "σ"),
            Output("stress_ratio", "σ/f.", "1", "σ/f"),
            Output("deflection", "Mid-span deflection.", "mm", "δ"),
            Output("span_over_deflection", "L/δ.", "1", "L/δ"),
            Output("deflection_utilisation", "Deflection over the governing limit.", "1", "δ/δ_lim"),
            Output("allowable_uniform_load", "Uniform load that brings the bars to f.", "kN/m**2", "q_f"),
            Output("uniform_load_for_deflection", "Uniform load that reaches the deflection limit.", "kN/m**2", "q_δ"),
            Output("bars_sharing", "Bars sharing the point load.", "1", "n"),
            Output("section_modulus", "Elastic section modulus of one bar.", "mm**3", "Z", intermediate=True),
            Output("bars_per_metre", "Bearing bars per metre width.", "1", "1000/s", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "Z = t·d²/6,   I = t·d³/12",
            "M = q·s·L²/8 + P·L/(4·n),   n = ⌊b/s⌋ + 1",
            "δ = 5·q·s·L⁴/(384·E·I) + P·L³/(48·E·I·n)",
            "q_f = 8·f·Z/(s·L²)",
        ),
        assumptions=(
            "Bearing bars simply supported, load shared only by the bars directly under it; cross bars and "
            "banding are ignored.",
        ),
        limitations=(
            "Does not check bar lateral buckling, cross-bar welds, fixing clips or local bearing; maker's load "
            "tables based on tests may allow more.",
        ),
        sources=(BEAM,),
        related=("mechanical/G-8006",),
        formula=_formula,
    )
)
