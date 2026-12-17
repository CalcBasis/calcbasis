"""mechanical/V-6001 — horizontal vessel on two saddles: reactions and longitudinal bending moments."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6001"
G = 9.80665

ZICK = Source(
    title="Zick, L. P., Stresses in large horizontal cylindrical pressure vessels on two saddle supports, "
    "Welding Journal Research Supplement, September 1951; beam statics",
    license_status="method_cited",
    note="The vessel is a beam of equivalent length L + 4H/3 carrying its weight 2Q as a uniform load w; each "
    "head hangs on the shell end with its weight (2H/3)·w acting 3H/8 beyond the tangent line, and the liquid "
    "pressure on the head adds an end couple w·R²/4 of opposite sense. Statics then give the moment over the "
    "saddle M_1 = Q·A·[1 − (1 − A/L + (R² − H²)/(2·A·L))/(1 + 4H/(3L))] and at mid-span M_2 = (Q·L/4)·"
    "[(1 + 2·(R² − H²)/L²)/(1 + 4H/(3L)) − 4A/L]. The equivalent length was read on 2026-12-17 in a public copy "
    "of the paper (slideshare.net/slideshow/zick/54858497), whose text does not show the equations; the head "
    "model and the two closed forms are restated from memory, and the unit tests check that the closed "
    "forms equal the statics of that model. The paper's equations were not read.",
    url="https://www.slideshare.net/slideshow/zick/54858497",
)


def moments(q: float, length: float, a: float, r: float, h: float) -> dict:
    """Beam statics of Zick's model: load per saddle q, tangent length, saddle distance, radius, head depth."""
    w = 2.0 * q / (length + 4.0 * h / 3.0)
    head = 2.0 * h / 3.0 * w  # weight of one head
    couple = w * (r * r) / 4.0 - head * 3.0 * h / 8.0  # sagging end moment at the tangent line
    hog = head * a + w * a * a / 2.0 - couple  # hogging moment over the saddle
    half = length / 2.0
    sag = q * (half - a) - head * half - w * half * half / 2.0 + couple
    return {"w": w, "saddle": hog, "midspan": sag, "shear": q - head - w * a}


def _formula(v, ctx):
    length, a = v["tangent_length"], v["saddle_distance"]
    r = v["shell_diameter"] / 2000.0
    h = v["head_depth"] / 1000.0
    if a >= length / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the saddle distance ({a:g} m) must be less than half the tangent length ({length:g} m).",
            hint="saddle_distance is measured from the tangent line to the centre of the nearer saddle.",
        )
    q = v["total_mass"] * G / 2.0
    m = moments(q, length, a, r, h)
    out = {
        "saddle_reaction": q / 1e3,
        "moment_at_saddle": m["saddle"] / 1e3,
        "moment_at_midspan": m["midspan"] / 1e3,
        "shear_at_saddle": m["shear"] / 1e3,
        "equivalent_load": m["w"] / 1e3,
        "equivalent_length": length + 4.0 * h / 3.0,
    }
    if v["shell_thickness"] is not None:
        t = v["shell_thickness"] / 1000.0
        out["midspan_bending_stress"] = m["midspan"] / (math.pi * r * r * t) / 1e6
    if a > 0.2 * length:
        ctx.warn(
            "saddles_far_from_heads",
            f"A/L = {a / length:.2f} is above 0.2; saddles are normally placed within 0.2 L of the tangent "
            "lines, where the moments over the saddles and at mid-span are of similar size.",
        )
    if m["midspan"] < 0.0:
        ctx.warn(
            "midspan_hogging",
            "The mid-span moment is negative: the vessel hogs over its whole length because the saddles are "
            "close together.",
        )
    return out


def _len(name: str, text: str, unit: str, symbol: str, zero: bool = False) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal vessel on two saddles: reactions and bending moments",
        version="1.0.0",
        summary=(
            "Load per saddle, longitudinal bending moment over the saddles and at mid-span, and the shear at "
            "the saddle of a horizontal vessel on two saddles, by the beam model of Zick's analysis with the "
            "heads allowed for."
        ),
        keywords=(
            "saddle support",
            "horizontal vessel",
            "Zick analysis",
            "bending moment at saddle",
            "saddle reaction",
            "longitudinal bending",
            "鞍座",
            "卧式容器",
            "鞍座反力",
            "跨中弯矩",
            "鞍座处弯矩",
            "卧罐",
        ),
        inputs=(
            Param(
                "total_mass",
                "Mass of the vessel with its contents (operating, or full of water for the test case).",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _len("tangent_length", "Length of the shell between the tangent lines of the heads.", "m", "L"),
            _len(
                "saddle_distance",
                "Distance from the tangent line to the centre of the nearer saddle.",
                "m",
                "A",
                zero=True,
            ),
            _len("shell_diameter", "Mean diameter of the shell.", "mm", "D"),
            _len(
                "head_depth",
                "Depth of the head from the tangent line (a quarter of the diameter for a 2:1 ellipsoidal "
                "head, half the diameter for a hemisphere, 0 for a flat end).",
                "mm",
                "H",
                zero=True,
            ),
            Param(
                "shell_thickness",
                "Shell thickness (optional; gives the bending stress at mid-span).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("saddle_reaction", "Load on each saddle.", "kN", "Q"),
            Output("moment_at_saddle", "Bending moment over the saddle (tension at the top).", "kN*m", "M_1"),
            Output("moment_at_midspan", "Bending moment at mid-span (tension at the bottom).", "kN*m", "M_2"),
            Output("shear_at_saddle", "Shear force in the shell just inboard of the saddle.", "kN", "V"),
            Output(
                "midspan_bending_stress",
                "Longitudinal bending stress at mid-span, M_2/(π·R²·t) (with the thickness).",
                "MPa",
                "σ_b",
            ),
            Output("equivalent_load", "Weight per length of the equivalent beam.", "kN/m", "w", intermediate=True),
            Output("equivalent_length", "L + 4H/3.", "m", "L_e", intermediate=True),
        ),
        formulas=(
            "Q = m·g/2, w = 2·Q/(L + 4·H/3)",
            "M_1 = Q·A·[1 − (1 − A/L + (R² − H²)/(2·A·L))/(1 + 4·H/(3·L))]",
            "M_2 = (Q·L/4)·[(1 + 2·(R² − H²)/L²)/(1 + 4·H/(3·L)) − 4·A/L]",
            "V = Q·(L − 2·A)/(L + 4·H/3)",
        ),
        assumptions=(
            "Two saddles placed symmetrically; the weight of vessel and contents spread evenly over the "
            "equivalent length; saddle reactions taken as point loads.",
            "R is the shell radius D/2.",
        ),
        limitations=(
            "Moments and reactions only. The stresses at the saddle (reduced effective section, tangential "
            "shear, circumferential bending at the horn, ring compression) need the full Zick analysis and "
            "are not part of this calculation.",
            "No wind, seismic or piping loads, no more than two saddles, no heavy local masses.",
        ),
        sources=(ZICK,),
        related=("mechanical/V-1012", "mechanical/V-1015"),
        formula=_formula,
    )
)
