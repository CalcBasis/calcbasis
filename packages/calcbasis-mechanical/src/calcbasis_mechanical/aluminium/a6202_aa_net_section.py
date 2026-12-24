"""mechanical/A-6202 — net section with staggered holes (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aa1967 import AA_NOTE, aa1967
from ._en1999 import EPS, bad, choice, load, positive

CALC_ID = "mechanical/A-6202"


def _formula(v, ctx):
    hole = v["hole_diameter"] + (25.4 / 32.0 if v["hole_made"] == "punched" else 0.0)
    rows = v["steps"] or ()
    straight = v["width"] - v["holes_straight"] * hole
    net = straight
    out = {"width_straight": straight, "deducted_hole": hole}
    if rows:
        zigzag = v["width"] - (len(rows) + 1) * hole + sum(row["pitch"] ** 2 / (4.0 * row["gage"]) for row in rows)
        out["width_zigzag"] = zigzag
        net = min(net, zigzag)
    if net <= 0.0:
        raise bad("The holes take away the whole width.", "Check the width and the holes.")
    if rows and sum(row["gage"] for row in rows) > v["width"] * (1.0 + EPS):
        raise bad("The gages add up to more than the width.", "Check the gages.")
    out["net_width"] = net
    out["net_area"] = net * v["thickness"]
    out["net_share"] = net / v["width"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Net section of aluminium plates with staggered holes (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Net width and net area of an aluminium plate or angle across a straight or a zigzag line of "
            "holes, by the 1967 US specification."
        ),
        keywords=(
            "aluminum net section staggered holes s2/4g",
            "net width chain of holes aluminum",
            "punched hole 1/32 aluminum net area",
            "铝合金 美标 净截面 错列孔",
            "铝合金 净宽 s²/4g 美标",
        ),
        inputs=(
            positive("width", "Gross width; for an angle the sum of the legs less the thickness.", "mm", "w"),
            positive("thickness", "Thickness.", "mm", "t"),
            positive("hole_diameter", "Diameter of the holes.", "mm", "D_h"),
            choice(
                "hole_made",
                "drilled also for reamed holes; punched holes count 1/32 inch (0.79 mm) larger.",
                "drilled",
                "punched",
            ),
            Param(
                "holes_straight",
                "Holes on the straight line across the plate.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=0,
                hard_max=50,
            ),
            Param(
                "steps",
                "Steps of the zigzag line, one row from each hole to the next.",
                kind="table",
                symbol="i",
                required=False,
                max_rows=40,
                fields=(
                    load("pitch", "Distance along the load.", "mm", "s"),
                    positive(
                        "gage",
                        (
                            "Distance across the load. For holes in different legs of an angle: sum of the gages from the "
                            "back, less the thickness."
                        ),
                        "mm",
                        "g",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("net_area", "Net area.", "mm**2", "A_n"),
            Output("net_width", "Net width that governs.", "mm", "w_n"),
            Output("width_straight", "Net width of the straight line.", "mm", "w_1"),
            Output("width_zigzag", "Net width of the zigzag line.", "mm", "w_2"),
            Output("deducted_hole", "Hole diameter that is taken off.", "mm", "D_n"),
            Output("net_share", "Net over gross width.", "1", "w_n/w"),
        ),
        formulas=(
            "D_n = D_h (drilled), D_h + 0.79 mm (punched)",
            "w_1 = w − n·D_n",
            "w_2 = w − Σ D_n + Σ s²/(4·g)",
            "w_n = min(w_1, w_2), A_n = w_n·t",
        ),
        assumptions=("The same thickness over the width; add up parts of different thickness yourself.",),
        limitations=(
            AA_NOTE,
            "Try every likely zigzag line; the smallest net width counts.",
            ("Angles connected by one leg count only a third of the other leg (section 5.1.7 of the specification)."),
        ),
        sources=(aa1967("Section 5.1.6", "Net section."),),
        related=(
            "mechanical/A-2003",
            "mechanical/A-6201",
            "mechanical/A-2007",
        ),
        formula=_formula,
    )
)
