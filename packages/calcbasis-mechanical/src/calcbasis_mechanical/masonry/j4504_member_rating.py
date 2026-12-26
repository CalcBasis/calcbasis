"""mechanical/J-4504 — safety grade of an existing masonry member (GB 50292)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50292

CALC_ID = "mechanical/J-4504"


_LIMITS = {"main": (1.00, 0.95, 0.90), "general": (1.00, 0.90, 0.85)}


def _formula(v, ctx):
    ratio = v["resistance"] / (v["importance"] * v["effect"])
    strength = 1 + sum(1 for limit in _LIMITS[v["member"]] if ratio < limit * (1.0 - 1e-9))
    faults = []
    if v["slenderness_ratio"] is not None and v["slenderness_ratio"] > 1.1 * (1.0 + 1e-9):
        faults.append("slenderness")
    if v["load_crack"] == "yes":
        faults.append("cracks from load")
    if v["settlement_crack"] > (5.0 if v["kind"] == "wall" else 1.5):
        faults.append("width of the crack")
    other = 3 if faults else 2
    if faults:
        ctx.warn(
            "c_or_d", f"Grade c or d for: {', '.join(faults)}. The inspector chooses between them by how bad it is."
        )
    if v["bow"] > 0.0 and v["kind"] == "column":
        if v["free_height"] is None:
            ctx.warn("bow_unchecked", "Give free_height to compare the bow with 1/300 of it.")
        elif v["bow"] > v["free_height"] / 300.0 * (1.0 + 1e-9):
            ctx.warn("bow", "The bow is above 1/300 of the free height. Put its extra moment into the resistance.")
    return {
        "grade": max(strength, other) if faults else strength,
        "strength_grade": strength,
        "ratio": ratio,
        "other_grade": other,
        "missing_resistance": max(1.0 - ratio, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Safety grade of an existing masonry member (GB 50292)",
        version="1.0.0",
        summary="Grade a to d of the safety of a masonry wall, column or lintel in an existing building, from the ratio of resistance to load effect, its slenderness, its cracks and its bow.",
        keywords=(
            "appraisal of existing buildings",
            "safety grade",
            "crack width in walls",
            "可靠性鉴定",
            "安全性鉴定",
            "评级",
            "承载能力",
            "裂缝宽度",
            "masonry",
            "砌体结构",
            "GB 50292",
        ),
        inputs=(
            Param(
                "member",
                "main: walls, columns and other parts whose failure brings down more. general: other members.",
                kind="choice",
                choices=("main", "general"),
            ),
            Param(
                "kind",
                "wall or column, for the width of cracks and for the bow.",
                kind="choice",
                choices=("wall", "column"),
            ),
            Param(
                "resistance",
                "Design resistance R of the member as it is. Same unit as the effect.",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("effect", "Design effect S of the loads.", symbol="S", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "importance",
                "Importance factor: 1.1, 1.0 or 0.9.",
                symbol="γ_0",
                required=False,
                default=1.0,
                default_reason="safety class 2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slenderness_ratio",
                "Slenderness of the member over the permitted value (mechanical/J-1401).",
                symbol="r_β",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "settlement_crack",
                "Width of the widest crack from settlement, temperature or shrinkage.",
                unit="mm",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="no crack",
                hard_min=0.0,
            ),
            Param(
                "load_crack",
                "yes: any crack from load, such as upright cracks below a beam or through the units.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="none found",
            ),
            Param(
                "bow",
                "Bow of a column.",
                unit="mm",
                symbol="e_b",
                required=False,
                default=0.0,
                default_reason="straight",
                hard_min=0.0,
            ),
            Param(
                "free_height",
                "Free height of the column, for the bow.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("grade", "Grade of the member, the worst of all. 1: a, 2: b, 3: c, 4: d.", "1", "G"),
            Output("strength_grade", "Grade for the resistance.", "1", "G_R"),
            Output("ratio", "Resistance over the load effect.", "1", "r"),
            Output("other_grade", "Grade for slenderness and cracks: 2 for a or b, 3 for c or d.", "1", "G_o"),
            Output("missing_resistance", "Share of the resistance that is missing for grade a.", "1", "d_R"),
        ),
        formulas=(
            "r = R/(γ_0·S)",
            "a: r ≥ 1.00; b: r ≥ 0.95 (main) or 0.90; c: r ≥ 0.90 (main) or 0.85; d: below",
            "c or d: slenderness above 1.1 times the limit, a crack from load, w > 5 mm in a wall, w > 1.5 mm in a column",
        ),
        assumptions=(
            "The resistance uses the strength found on site and the section that is left.",
            "A fault that calls for grade c or d counts as c here.",
        ),
        limitations=(
            "GB 55021-2021, 4.2.3 has replaced clauses 5.4.2 and 5.4.3 since April 2022. It keeps the ratio R/(γ_0·S) but prints no limits, so those of GB 50292 are used here.",
            "Check the joints, the details and the sway of the building as well: the lowest grade counts (5.4.3, 5.4.4).",
            "Main members of grade c need measures; those of grade d need them at once.",
        ),
        sources=(
            gb50292("5.4.2 to 5.4.6", "Tables 5.4.2 and 5.4.3; cracks from load, wide cracks and the bow of columns."),
        ),
        related=(
            "mechanical/J-1401",
            "mechanical/J-2001",
            "mechanical/J-4512",
            "mechanical/J-4502",
        ),
        formula=_formula,
    )
)
