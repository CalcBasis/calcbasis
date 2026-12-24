"""mechanical/C-4410 — Beam on piles below a masonry wall: arching of the wall (JGJ 94)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import jgj94, positive, statics

CALC_ID = "mechanical/C-4410"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."


def _formula(v, ctx):
    q, clear = v["wall_load"], v["clear_span"]
    span = 1.05 * clear
    factor = 3.14 if v["span"] == "interior" else 2.4
    base = factor * (v["beam_modulus"] * v["beam_inertia"] / (v["wall_modulus"] * v["wall_thickness"])) ** (1.0 / 3.0)
    result = {"load_base": base, "design_span": span}
    if base >= clear:
        return result | {
            "peak_load": q,
            "support_moment": q * span**2 / 12.0,
            "span_moment": q * span**2 / 24.0,
            "shear": q * clear / 2.0,
            "saving": 0.0,
        }
    peak = q * span / base
    support = peak * base**2 / 12.0 * (2.0 - base / span)
    if base < clear / 2.0 or v["opening"] == "yes":
        middle = peak * base**3 / (12.0 * span)
    else:
        middle = peak / 12.0 * (span * (6.0 * base - 3.0 * span + 0.5 * span**2 / base) - base**2 * (4.0 - base / span))
    return result | {
        "peak_load": peak,
        "support_moment": support,
        "span_moment": middle,
        "shear": peak * base / 2.0,
        "saving": 100.0 * (1.0 - support / (q * span**2 / 12.0)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam on piles below a masonry wall: arching of the wall (JGJ 94)",
        version="1.0.0",
        summary="Bending moments and shear in the continuous beam on a row of piles below a masonry wall, with the load gathered at the piles because the wall arches, to JGJ 94-2008, Appendix G.",
        keywords=(
            "wall on piles",
            "pile cap beam",
            "grade beam",
            "masonry wall",
            "arching",
            "wall beam",
            "continuous beam",
            "strip pile cap",
            "triangular load",
            "墙下承台梁",
            "条形承台梁",
            "砌体墙",
            "墙梁",
            "倒置弹性地基梁",
            "连续梁",
            "桩基承台梁",
            "JGJ 94",
        ),
        inputs=(
            positive("wall_load", "Load of wall, floors and beam on the beam, spread evenly.", "kN/m", "q"),
            positive("clear_span", "Clear distance between two neighbouring piles.", "m", "L"),
            positive("beam_modulus", "Elastic modulus of the concrete of the beam.", "MPa", "E_n"),
            positive("beam_inertia", "Second moment of area of the beam.", "m**4", "I"),
            positive("wall_modulus", "Elastic modulus of the masonry.", "MPa", "E_k"),
            positive("wall_thickness", "Thickness of the wall.", "m", "b_k"),
            Param("span", "Place of the span.", kind="choice", choices=("interior", "end")),
            Param(
                "opening",
                "yes for a door or window in the wall at the middle of the span.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most spans have a full wall",
            ),
        ),
        outputs=(
            Output("support_moment", "Moment at the piles, tension on top. Value without sign.", "kN*m", "M_s"),
            Output("span_moment", "Moment in the middle of the span, tension at the bottom.", "kN*m", "M_f"),
            Output("shear", "Largest shear.", "kN", "Q"),
            Output("load_base", "Length over which the load of one side of a pile is spread.", "m", "a_0"),
            Output("peak_load", "Load at the edge of the pile.", "kN/m", "p_0"),
            Output("design_span", "Span for the calculation.", "m", "L_c"),
            Output("saving", "Reduction of the moment at the piles by the arching.", "percent", "ΔM"),
        ),
        formulas=(
            "L_c = 1.05·L",
            "a_0 = 3.14·∛(E_n·I/(E_k·b_k)), end span: 2.4 in place of 3.14",
            "p_0 = q·L_c/a_0",
            "M_s = p_0·a_0²/12·(2 − a_0/L_c)",
            "M_f = p_0·a_0³/(12·L_c) for a_0 < L/2, and with an opening",
            "M_f = p_0/12·(L_c·(6·a_0 − 3·L_c + 0.5·L_c²/a_0) − a_0²·(4 − a_0/L_c)) for L/2 ≤ a_0 < L",
            "Q = p_0·a_0/2",
            "a_0 ≥ L: M_s = q·L_c²/12, M_f = q·L_c²/24, Q = q·L/2",
        ),
        assumptions=(
            "The beam has six or more spans of about the same length. With fewer spans, use the triangular loads on the real beam.",
            "The wall is one with the beam and tall enough to arch.",
        ),
        limitations=(
            SCOPE,
            "Do not use it while the wall is built: fresh masonry does not arch.",
            "If a pile stands below an opening and the masonry between beam and opening is lower than the opening is wide, calculate this part as a simple beam, 1.05 times as long as the opening is wide, with the pile load as a point load.",
            "The moments are those of a beam with fixed ends in each span; end spans get larger moments in the span if the end support can turn.",
        ),
        sources=(
            jgj94("Appendix G, Table G.0.1 and Figure G.0.1", "Moments and shear of the beam below a wall."),
            statics,
        ),
        related=(
            "mechanical/C-4408",
            "mechanical/C-4409",
            "mechanical/C-7003",
        ),
        formula=_formula,
    )
)
