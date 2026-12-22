"""mechanical/L-3213 — effective slenderness and end-effect factor, EN 1991-1-4 7.13."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4, interpolate, length

CALC_ID = "mechanical/L-3213"
# Figure 7.36: ψ_λ at λ = 1, 10, 70 and 200 for each solidity, read from the figure.
LAMBDA = (1.0, 10.0, 70.0, 200.0)
CURVES = {
    0.1: (0.99, 0.99, 1.0, 1.0),
    0.5: (0.885, 0.91, 0.97, 1.0),
    0.9: (0.825, 0.875, 0.96, 1.0),
    0.95: (0.73, 0.80, 0.94, 1.0),
    1.0: (0.60, 0.695, 0.915, 1.0),
}


def effective_slenderness(position: str, section: str, el: float, b: float) -> float:
    """Table 7.16; the factor on l/b is interpolated for 15 m < l < 50 m."""
    short, tall = (1.0, 0.7) if position == "end_plates" or section == "circular" else (2.0, 1.4)
    slenderness = interpolate(((15.0, short), (50.0, tall)), el) * el / b
    return max(slenderness, 70.0) if position == "end_plates" else min(slenderness, 70.0)


def end_effect(slenderness: float, solidity: float) -> float:
    """Figure 7.36, linear in log λ and between the solidity curves."""
    x = math.log10(slenderness)
    values = tuple(
        (phi, interpolate(tuple(zip((math.log10(a) for a in LAMBDA), curve, strict=True)), x))
        for phi, curve in CURVES.items()
    )
    return interpolate(values, solidity)


def _formula(v, ctx):
    el, b = v["length"], v["width"]
    if b > el:
        ctx.warn("wider_than_long", "Table 7.16 assumes b ≤ l; swap the two dimensions.")
    lam = effective_slenderness(v["position"], v["section"], el, b)
    if lam < 1.0:
        ctx.warn("below_figure", "λ is below 1 where Figure 7.36 starts; the value at 1 was used.")
    return {"end_effect_factor": end_effect(lam, v["solidity"]), "effective_slenderness": lam}


register(
    Calculation(
        id=CALC_ID,
        name="End-effect factor and effective slenderness (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "End-effect factor ψ_λ of EN 1991-1-4 7.13 that reduces force coefficients for wind flowing around the "
            "free end: the effective slenderness λ from length, width, section type and end condition (Table 7.16) "
            "and ψ_λ by λ and solidity ratio (Figure 7.36)."
        ),
        keywords=(
            "EN 1991-1-4",
            "end-effect factor",
            "effective slenderness",
            "solidity ratio",
            "free-end flow",
            "欧标端部效应系数",
            "有效长细比 风",
            "实积比",
        ),  # fmt: skip
        inputs=(
            Param(
                "section",
                "circular (cylinders) or other (polygonal, rectangular, sharp-edged sections and lattices).",
                kind="choice",
                choices=("circular", "other"),
            ),  # fmt: skip
            Param(
                "position",
                "free_end (rows 1 to 3 of Table 7.16) or end_plates (row 4: both ends against surfaces at least 2.5 b wide).",
                kind="choice",
                choices=("free_end", "end_plates"),
                default="free_end",
                default_reason="Chimneys, masts and members with a free end.",
            ),  # fmt: skip
            length("length", "Length of the element; twice the actual length when mirrored at a wall (row 3).", "l"),
            length("width", "Width or diameter across the wind.", "b"),
            Param(
                "solidity",
                "Solidity ratio A/A_c.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="Solid element.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("end_effect_factor", "End-effect factor.", "1", "ψ_λ"),
            Output("effective_slenderness", "Effective slenderness.", "1", "λ"),
        ),
        formulas=(
            "circular: λ = min(k l/b, 70), k = 1.0 (l ≤ 15 m) to 0.7 (l ≥ 50 m)",
            "other: λ = min(k l/b, 70), k = 2.0 (l ≤ 15 m) to 1.4 (l ≥ 50 m)",
            "end plates: λ = max(k l/b, 70), k = 1.0 to 0.7",
            "ψ_λ = f(λ, φ) from Figure 7.36",
        ),
        assumptions=(
            "Between 15 and 50 m the factor on l/b is interpolated linearly.",
            "ψ_λ is linear in log λ between λ = 1, 10, 70 and 200 and linear in φ between the curves.",
        ),
        limitations=(
            "The figure gives indicative values; the points were read from it to about 0.005.",
            "Below φ = 0.1 the lowest curve is used.",
        ),
        sources=(
            en1991_1_4(
                "7.13, Table 7.16, Figure 7.36, expression (7.28)",
                "Effective slenderness by length, section and end condition; curve values read from an enlarged "
                "rendering of the figure.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3205", "mechanical/L-3206", "mechanical/L-3208", "mechanical/L-3209"),
        formula=_formula,
    )
)
