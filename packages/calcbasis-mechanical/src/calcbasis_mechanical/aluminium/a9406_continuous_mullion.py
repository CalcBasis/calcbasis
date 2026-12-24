"""mechanical/A-9406 — moments and deflections of continuous mullions (statics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import YOUNG, load, positive
from ._sheet_shell import mechanics

CALC_ID = "mechanical/A-9406"
STEPS = 400


def _bend(near, hog, load_, x):
    """Twice integrated moment of a span at x."""
    return near * x**3 / 6.0 - load_ * x**4 / 24.0 - hog * x**2 / 2.0


def _formula(v, ctx):
    spans, load_ = [row["length"] for row in v["spans"]], v["line_load"]
    top, bottom, count = v["top_overhang"], v["bottom_overhang"], len(spans)
    # hogging moments at the supports are positive; unknowns are the inner supports (three-moment equation)
    ends = (load_ * bottom**2 / 2.0, load_ * top**2 / 2.0)
    inner = count - 1
    upper, right = [0.0] * inner, [0.0] * inner
    for i in range(inner):
        one, two = spans[i], spans[i + 1]
        value = load_ * (one**3 + two**3) / 4.0
        value -= ends[0] * one if i == 0 else 0.0
        value -= ends[1] * two if i == inner - 1 else 0.0
        pivot = 2.0 * (one + two) - (one * upper[i - 1] if i else 0.0)
        upper[i] = two / pivot
        right[i] = (value - (one * right[i - 1] if i else 0.0)) / pivot
    for i in range(inner - 2, -1, -1):
        right[i] -= upper[i] * right[i + 1]
    hog = [ends[0], *right, ends[1]]
    reactions = [0.0] * (count + 1)
    reactions[0], reactions[-1] = load_ * bottom, load_ * top
    sag, shear, slopes = 0.0, max(reactions), []
    for i, span in enumerate(spans):
        near = load_ * span / 2.0 + (hog[i] - hog[i + 1]) / span
        far = load_ * span - near
        reactions[i] += near
        reactions[i + 1] += far
        shear = max(shear, abs(near), abs(far))
        place = min(span, max(0.0, near / load_))
        sag = max(sag, near * place - load_ * place**2 / 2.0 - hog[i])
        slopes.append(near)
    out = {"support_moment": max(hog) / 1.0e6, "span_moment": sag / 1.0e6, "shear": shear / 1.0e3}
    out["design_moment"] = max(out["support_moment"], out["span_moment"])
    out["largest_reaction"], out["least_reaction"] = max(reactions) / 1.0e3, min(reactions) / 1.0e3
    if v["inertia"] is not None:
        stiff = YOUNG * v["inertia"]
        worst = (0.0, 1.0)
        for i, span in enumerate(spans):
            turn = _bend(slopes[i], hog[i], load_, span) / span
            for k in range(1, STEPS):
                x = span * k / STEPS
                move = abs(turn * x - _bend(slopes[i], hog[i], load_, x)) / stiff
                worst = max(worst, (move, span), key=lambda item: item[0] / item[1])
        out["deflection"], out["deflection_ratio"] = worst[0], worst[1] / worst[0]
    if out["least_reaction"] < 0.0:
        ctx.warn("uplift", "One support pulls the other way. Its anchor must carry this force in both directions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moments of continuous curtain wall mullions",
        version="1.0.0",
        summary=(
            "Moments, reactions and deflection of a mullion over one to eight spans of any length under "
            "even wind load, with overhangs at the ends."
        ),
        keywords=(
            "continuous mullion two span moment",
            "double span aluminum mullion reaction",
            "curtain wall mullion short span bracket",
            "幕墙立柱 双跨梁 内力",
            "多跨立柱 弯矩 支座反力",
            "铝立柱 连续梁 挠度",
        ),
        inputs=(
            Param(
                "spans",
                "Spans from the bottom to the top.",
                kind="table",
                symbol="l_i",
                min_rows=1,
                max_rows=8,
                fields=(positive("length", "Span between two brackets.", "mm", "l"),),
            ),
            positive("line_load", "Even load along the mullion.", "kN/m", "q"),
            load(
                "bottom_overhang", "Length below the lowest bracket.", "mm", "a_1", default=0.0, default_reason="None."
            ),
            load("top_overhang", "Length above the highest bracket.", "mm", "a_2", default=0.0, default_reason="None."),
            positive("inertia", "Second moment of area, for the deflection.", "mm**4", "I", required=False),
        ),
        outputs=(
            Output("design_moment", "Largest moment in the mullion.", "kN*m", "M_max"),
            Output("support_moment", "Largest moment over a bracket.", "kN*m", "M_s"),
            Output("span_moment", "Largest moment in a span.", "kN*m", "M_f"),
            Output("shear", "Largest shear force.", "kN", "V_max"),
            Output("largest_reaction", "Largest reaction of a bracket.", "kN", "R_max"),
            Output(
                "least_reaction", "Smallest reaction of a bracket; negative when it pulls the other way.", "kN", "R_min"
            ),
            Output("deflection", "Deflection in the span where it is largest for its length.", "mm", "δ"),
            Output("deflection_ratio", "Span over the deflection there.", "1", "l/δ"),
        ),
        formulas=(
            "M_(i−1)·l_i + 2·M_i·(l_i + l_(i+1)) + M_(i+1)·l_(i+1) = q·(l_i³ + l_(i+1)³)/4",
            "end supports: M_0 = q·a_1²/2, M_n = q·a_2²/2",
            "V_i = q·l_i/2 + (M_(i−1) − M_i)/l_i at the lower end of span i",
            "M_f = V_i²/(2·q) − M_(i−1)",
            "E·I·δ″ = −M(x) in each span",
        ),
        assumptions=(
            ("The mullion runs through over all spans with one section and turns freely on its brackets."),
            "The brackets do not give way.",
            "The load covers all spans.",
        ),
        limitations=(
            "Sleeves that let mullions of several floors slide are hinges and end the row of spans.",
            "The deflection of the overhangs is not given.",
            "Load on some spans only can give larger moments in long spans.",
        ),
        sources=(
            mechanics(
                "Three-moment equation for continuous beams",
                ("Continuous beam on rigid supports with overhangs under even load, solved support by support."),
            ),
        ),
        related=(
            "mechanical/A-9401",
            "mechanical/A-9402",
            "mechanical/A-1002",
        ),
        formula=_formula,
    )
)
