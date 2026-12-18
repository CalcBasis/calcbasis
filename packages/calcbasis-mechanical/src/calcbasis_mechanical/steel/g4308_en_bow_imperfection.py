"""mechanical/G-4308 — initial bow imperfection of members e_0/L, EN 1993-1-1 table 5.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4308"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.3.2(3)b, table 5.1, 5.3.2(7) (2005 edition)",
    note="Design values of the initial local bow imperfection e_0/L by buckling curve, for elastic and plastic "
    "analysis: a0 1/350 and 1/300, a 1/300 and 1/250, b 1/250 and 1/200, c 1/200 and 1/150, d 1/150 and 1/100. "
    "The bow may be replaced by a uniform load 8·N_Ed·e_0/L² with end forces 4·N_Ed·e_0/L. Five pairs of "
    "values cited; "
    "checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)

BOW = {
    "a0": (350.0, 300.0),
    "a": (300.0, 250.0),
    "b": (250.0, 200.0),
    "c": (200.0, 150.0),
    "d": (150.0, 100.0),
}


def bow_denominator(curve, analysis):
    """L/e_0 for the buckling curve and the kind of analysis."""
    if curve not in BOW:
        raise CalcError("invalid_value", f"Unknown buckling curve {curve!r}.", hint="Use a0, a, b, c or d.")
    if analysis not in ("elastic", "plastic"):
        raise CalcError("invalid_value", "analysis must be elastic or plastic.", hint="Use 'elastic' or 'plastic'.")
    return BOW[curve][0 if analysis == "elastic" else 1]


def _formula(v, ctx):
    denominator = bow_denominator(v["buckling_curve"], v["analysis"])
    length = v["length"] * 1000.0
    bow = length / denominator
    out = {"bow_imperfection": bow, "length_over_bow": denominator}
    if v["axial_force"] is not None:
        out["equivalent_load"] = 8.0 * v["axial_force"] * bow / length**2 * 1000.0
        out["end_force"] = 4.0 * v["axial_force"] * bow / length
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Member bow imperfection e_0 and equivalent load (EN 1993-1-1 table 5.1)",
        version="1.0.0",
        summary=(
            "Design value of the initial bow of a compression member for second-order analysis, by "
            "EN 1993-1-1 table 5.1: a fraction of the member length that depends on the buckling curve and on "
            "whether the analysis is elastic or plastic. With the axial force it also gives the equivalent "
            "uniform load 8·N_Ed·e_0/L² and its end forces."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "bow imperfection",
            "initial bow e0",
            "member imperfection",
            "equivalent uniform load",
            "table 5.1",
            "e0/L",
            "欧标",
            "构件初始弯曲缺陷",
            "等效均布力",
            "初弯曲",
            "屈曲曲线",
        ),
        inputs=(
            Param(
                "buckling_curve",
                "Buckling curve of the member about the axis considered (G-2203).",
                kind="choice",
                choices=("a0", "a", "b", "c", "d"),
            ),
            Param("analysis", "Global analysis: elastic or plastic.", kind="choice", choices=("elastic", "plastic")),
            Param("length", "Member length.", unit="m", symbol="L", **_POS),
            Param(
                "axial_force",
                "Design compression in the member, for the equivalent load. Optional.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("bow_imperfection", "Design value of the initial bow.", "mm", "e_0"),
            Output("equivalent_load", "Equivalent uniform load, when N_Ed is given.", "kN/m", "q_0"),
            Output("length_over_bow", "L/e_0 from table 5.1.", "1", intermediate=True),
            Output("end_force", "Reaction of the equivalent load at each end.", "kN", intermediate=True),
        ),
        formulas=(
            "e_0 = L/n,   n from table 5.1 by buckling curve and analysis",
            "q_0 = 8·N_Ed·e_0/L²",
            "end forces: 4·N_Ed·e_0/L",
        ),
        assumptions=(
            "The bow is a half sine wave or parabola over the member length, in the least favourable direction.",
        ),
        limitations=(
            "Needed in the global analysis only for slender members with moment-resisting ends in sway "
            "frames; otherwise the member checks of clause 6.3 already include it.",
            "The National Annex may set other values.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4307", "mechanical/G-2203", "mechanical/G-4405"),
        formula=_formula,
    )
)
