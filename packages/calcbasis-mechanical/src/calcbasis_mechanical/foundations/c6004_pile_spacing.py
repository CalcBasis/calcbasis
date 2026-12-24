"""mechanical/C-6004 — Least spacing of piles (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj94, positive
from ._piles import SCOPE

CALC_ID = "mechanical/C-6004"
# factors on d in a large group of friction piles and in all other groups: unsaturated or granular soil, saturated clay
_SHAFT = {
    "bored": ((3.0, 3.0), (3.0, 3.0)),
    "partial_displacement": ((3.5, 3.0), (4.0, 3.5)),
    "displacement": ((4.0, 3.5), (4.5, 4.0)),
}
# factors on D and on d for bells that are rammed or squeezed into the soil
_RAMMED = (((2.2, 4.0), (2.0, 3.5)), ((2.5, 4.5), (2.2, 4.0)))


def _formula(v, ctx):
    d, bell, kind = v["pile_size"], v.get("bell_diameter"), v["pile_kind"]
    belled = kind in ("bored_bell", "rammed_bell")
    if belled != (bell is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bell_diameter belongs to piles with a bell, and they need it.",
            hint="Give bell_diameter for bored_bell and rammed_bell, and leave it out for the other kinds.",
        )
    if belled and bell < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bell is smaller than the shaft.",
            hint="Check pile_size and bell_diameter.",
        )
    along, across = v.get("spacing"), v.get("other_spacing")
    if across is not None and along is None:
        raise CalcError("missing_input", f"{CALC_ID}: other_spacing needs spacing too.", hint="Give both distances.")
    even = across is None or abs(across - along) <= 1e-9 * along
    large = v["rows"] >= 3 and v["pile_count"] >= 9 and v["action"] == "friction"
    column = 0 if large and even else 1
    clay = 1 if v["soil"] == "saturated_clay" else 0
    if kind == "bored_bell":
        wide = bell > 2.0
        need = (bell + 2.0 if wide else 2.0 * bell) if column == 0 else (bell + 1.5 if wide else 1.5 * bell)
    elif kind == "rammed_bell":
        on_bell, on_shaft = _RAMMED[clay][column]
        need = max(on_bell * bell, on_shaft * d)
    else:
        need = _SHAFT[kind][clay][column] * d
        if kind == "bored" and v["action"] == "end_bearing":
            need = 2.5 * d
    if belled and bell > 3.0 * d * (1.0 + 1e-9):
        ctx.warn("bell_too_wide", "The bell is wider than three times the shaft (GB 50007-2011, 8.5.3).")
    result = {"least_spacing": need, "spacing_ratio": need / d, "large_group": 1.0 if column == 0 else 0.0}
    if along is not None:
        there = min(along, across) if across is not None else along
        use = 100.0 * need / there
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_close", f"The piles stand {there:g} m apart, but need {need:.4g} m.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least spacing of piles (JGJ 94)",
        version="1.0.0",
        summary="Smallest distance between the centres of piles for the way they are made, the soil, the size of the group and a bell, to JGJ 94-2008, Table 3.3.3.",
        keywords=(
            "pile spacing",
            "桩间距",
            "桩和桩之间",
            "隔多远",
            "centre distance",
            "pile layout",
            "displacement pile",
            "bored pile",
            "belled pile",
            "桩距",
            "最小中心距",
            "基桩布置",
            "挤土桩",
            "非挤土灌注桩",
            "扩底桩",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "pile_kind",
                "How the pile is made: bored (soil is taken out), partial_displacement (open or preaugered piles), displacement (driven or jacked closed piles), bored_bell (drilled or dug with a bell), rammed_bell (bell rammed or squeezed into the soil).",
                kind="choice",
                choices=("bored", "partial_displacement", "displacement", "bored_bell", "rammed_bell"),
            ),
            positive("pile_size", "Diameter of a round pile or side of a square pile.", "m", "d"),
            positive("bell_diameter", "Diameter of the bell.", "m", "D", False),
            Param(
                "soil",
                "Soil around the pile. Saturated sand and gravel belong to the first choice.",
                kind="choice",
                choices=("unsaturated_or_granular", "saturated_clay"),
            ),
            Param("rows", "Number of rows of piles.", symbol="n_r", whole=True, hard_min=1.0),
            Param("pile_count", "Number of piles in the group.", symbol="n", whole=True, hard_min=1.0),
            Param(
                "action",
                "How the pile carries: mostly by friction, or mostly by end bearing.",
                kind="choice",
                choices=("friction", "end_bearing"),
                default="friction",
                default_reason="friction piles need the larger distance",
            ),
            positive("spacing", "Distance of the centres that is planned.", "m", "s", False),
            positive("other_spacing", "Distance in the other direction, when it differs.", "m", "s_2", False),
        ),
        outputs=(
            Output("least_spacing", "Smallest distance between the centres.", "m", "s_min"),
            Output("spacing_ratio", "This distance over the size of the pile.", "1", "s_min/d"),
            Output(
                "large_group", "1 when the column for large groups of friction piles applies, otherwise 0.", "1", "k_g"
            ),
            Output("utilization", "Distance that is needed over the planned one.", "percent", "η"),
        ),
        formulas=(
            "large group: ≥ 3 rows, ≥ 9 friction piles, equal spacing",
            "bored: s_min = 3·d; end bearing: 2.5·d",
            "partly displacing: 3.5·d or 3·d, in saturated clay 4·d or 3.5·d",
            "displacing: 4·d or 3.5·d, in saturated clay 4.5·d or 4·d",
            "bored bell: 2·D or 1.5·D; for D > 2 m: D + 2 m or D + 1.5 m",
            "rammed bell: max(2.2·D, 4·d) or max(2·D, 3.5·d)",
            "rammed bell in saturated clay: max(2.5·D, 4.5·d) or max(2.2·D, 4·d)",
            "η = s_min/min(s, s_2)",
        ),
        assumptions=(
            "The first value of each pair is for a large group, the second for all other groups.",
            "Different distances along and across put the group in the second column (note 2 of the table).",
        ),
        limitations=(
            SCOPE,
            "The code lets local experience reduce the distance when measures keep the soil from being pushed aside.",
            "A wider spacing can be needed for the settlement or to keep driven piles from lifting their neighbours.",
            "Bored end-bearing piles use 2.5·d in every group. The table says so for its second column, which is the one for piles that are not friction piles.",
        ),
        sources=(
            jgj94("3.3.3, Table 3.3.3", "Least distances between pile centres."),
            gb50007("8.5.3", "At least 3·d for friction piles and 1.5·D for bells; bells up to 3·d."),
        ),
        related=(
            "mechanical/C-6007",
            "mechanical/C-6001",
            "mechanical/C-6103",
        ),
        formula=_formula,
    )
)
