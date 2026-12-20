"""mechanical/G-9202 — flat or chequer floor plate under uniform load: Navier series or one-way strip."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9202"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
TERMS = 99  # highest odd term in each direction

NAVIER = Source(
    title="Navier double-series solution for a simply supported rectangular plate (Timoshenko & "
    "Woinowsky-Krieger, Theory of Plates and Shells, ch. 5)",
    license_status="public_domain",
    note="w = 16q/(π⁶D)·ΣΣ sin(mπx/a)·sin(nπy/b)/(m·n·((m/a)² + (n/b)²)²), m, n odd; M_x = −D(w,xx + ν·w,yy), "
    "M_y = −D(w,yy + ν·w,xx); D = E·t³/(12(1 − ν²)). Evaluated at the centre with terms up to 99. "
    "Plate supported on two opposite edges only: a strip of unit width spanning between them.",
)


def navier_centre(a: float, b: float, q: float, d: float, nu: float) -> tuple[float, float, float]:
    """Centre deflection and moments per unit width of a simply supported plate (consistent units)."""
    w = mx = my = 0.0
    for m in range(1, TERMS + 1, 2):
        for n in range(1, TERMS + 1, 2):
            sign = (-1) ** ((m - 1) // 2 + (n - 1) // 2)  # sin(mπ/2)·sin(nπ/2)
            den = m * n * ((m / a) ** 2 + (n / b) ** 2) ** 2
            w += sign / den
            ax, ay = (m / a) ** 2, (n / b) ** 2
            mx += sign * (ax + nu * ay) / den
            my += sign * (ay + nu * ax) / den
    c = 16.0 * q / (math.pi**6 * d)
    return c * w, c * math.pi**2 * d * mx, c * math.pi**2 * d * my


def _formula(v, ctx):
    a, b, t, q = v["short_span"], v["long_span"], v["thickness"], v["load"] * 1e-3  # N/mm²
    e, nu, f = v["elastic_modulus"], 0.3, v["design_strength"]
    if b < a:
        a, b = b, a
    d = e * t**3 / (12.0 * (1.0 - nu**2))
    if v["support"] == "four_edges":
        w, mx, my = navier_centre(a, b, q, d, nu)
    else:
        w = 5.0 * q * a**4 / (384.0 * d)
        mx, my = q * a**2 / 8.0, nu * q * a**2 / 8.0
    m_max = max(mx, my)
    stress = 6.0 * m_max / t**2
    out = {
        "deflection": w,
        "moment_short": mx / 1e3,
        "moment_long": my / 1e3,
        "bending_stress": stress,
        "stress_ratio": stress / f,
        "plate_rigidity": d * 1e-6,
        "deflection_coefficient": w * d / (q * a**4),
        "moment_coefficient": mx / (q * a**2),
    }
    if stress > f:
        ctx.warn("stress_exceeded", f"The bending stress {stress:.0f} MPa exceeds {f:.0f} MPa.")
    if w > 0.5 * t:
        ctx.warn(
            "large_deflection",
            f"The deflection {w:.1f} mm is more than half the thickness: membrane action makes the small-"
            "deflection result conservative for stress but the plate will feel springy.",
        )
    if v.get("deflection_ratio") is not None:
        lim = a / v["deflection_ratio"]
        out["deflection_utilisation"] = w / lim
        if w > lim:
            ctx.warn("deflection_exceeded", f"The deflection exceeds the short span over {v['deflection_ratio']:g}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor plate under uniform load (flat or chequer plate)",
        version="1.0.0",
        summary=(
            "Centre deflection, bending moments and bending stress of a rectangular steel floor plate under a "
            "uniform load, simply supported on all four edges (Navier double series) or on two opposite edges "
            "(one-way strip). Use the plain thickness of a chequer plate, without the raised pattern."
        ),
        keywords=(
            "floor plate",
            "chequer plate",
            "checker plate deflection",
            "rectangular plate uniform load",
            "Navier plate",
            "花纹钢板",
            "钢铺板 挠度",
            "四边简支板",
        ),
        inputs=(
            Param("short_span", "Span between supports in the short direction.", unit="mm", symbol="a", **_POS),
            Param("long_span", "Span in the long direction.", unit="mm", symbol="b", **_POS),
            Param("thickness", "Plate thickness (plain, excluding chequer pattern).", unit="mm", symbol="t", **_POS),
            Param("load", "Uniform load.", unit="kN/m**2", symbol="q", **_POS),
            Param(
                "support",
                "four_edges: simply supported all round. two_edges: on the two long edges only, "
                "spanning the short way.",
                kind="choice",
                choices=("four_edges", "two_edges"),
            ),
            Param("design_strength", "Design bending strength of the plate.", unit="MPa", symbol="f", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=206000.0,
                default_reason="Steel, as in GB 50017 (use 210 000 for EN).",
                **_POS,
            ),
            Param(
                "deflection_ratio",
                "Deflection limit as a ratio of the short span (150 means a/150).",
                unit="1",
                symbol="a/δ_lim",
                required=False,
                hard_min=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("deflection", "Centre deflection.", "mm", "w"),
            Output("moment_short", "Moment per unit width spanning the short way, at the centre.", "kN*m/m", "M_x"),
            Output("moment_long", "Moment per unit width spanning the long way, at the centre.", "kN*m/m", "M_y"),
            Output("bending_stress", "Largest bending stress 6M/t².", "MPa", "σ"),
            Output("stress_ratio", "σ/f.", "1", "σ/f"),
            Output("deflection_utilisation", "Deflection over its limit.", "1", "w/w_lim"),
            Output("plate_rigidity", "Flexural rigidity D.", "kN*m", "D", intermediate=True),
            Output("deflection_coefficient", "w·D/(q·a⁴).", "1", "α", intermediate=True),
            Output("moment_coefficient", "M_x/(q·a²).", "1", "β", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "D = E·t³/(12(1 − ν²))",
            "w = 16q/(π⁶D)·ΣΣ sin(mπ/2)·sin(nπ/2)/(m·n·((m/a)² + (n/b)²)²)",
            "M_x = −D(w,xx + ν·w,yy),   σ = 6M/t²",
            "two edges:  w = 5qa⁴/(384D),   M = qa²/8",
        ),
        assumptions=(
            "Small-deflection elastic plate theory, ν = 0.3, edges free to rotate and (for four edges) held "
            "down at the corners.",
        ),
        limitations=(
            "Stiffened plates, clamped or continuous edges, point loads and the stiffening effect of the "
            "chequer pattern are not covered.",
        ),
        sources=(NAVIER,),
        related=("mechanical/G-9201", "mechanical/G-5001"),
        formula=_formula,
    )
)
