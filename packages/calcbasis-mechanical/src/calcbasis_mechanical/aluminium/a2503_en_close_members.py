"""mechanical/A-2503 — closely spaced built-up members (EN 1999-1-1)."""

from __future__ import annotations

from math import ceil

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, positive

CALC_ID = "mechanical/A-2503"


def _formula(v, ctx):
    star = v["arrangement"] == "star"
    limit = (70.0 if star else 15.0) * v["minimum_radius"]
    spaces = ceil(v["length"] / limit * (1.0 - EPS))
    out = {"spacing_limit": limit, "spaces_needed": float(spaces), "even_spacing": v["length"] / spaces}
    if v["spacing"] is not None:
        out["utilization"] = v["spacing"] / limit
        if out["utilization"] > 1.0 + EPS:
            ctx.warn(
                "spacing_too_large",
                "The parts do not act as one member. Count the shear stiffness (A-2502) or add connections.",
            )
    if v["radius_0"] is not None:
        if not star:
            raise bad("radius_0 is only for angles placed in a star.", "Leave it out for parts side by side.")
        out["radius_y"] = 0.87 * v["radius_0"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Connection spacing of closely spaced aluminium members (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Largest distance between the packing plates, bolts or welds of double angles, double channels "
            "and star-shaped angles, so that Eurocode 9 lets them count as one member."
        ),
        keywords=(
            "closely spaced built-up aluminium members Eurocode 9",
            "double angle packing plate spacing aluminum strut",
            "star battened angles 70 i min EN 1999",
            "铝合金 双角钢 填板间距 欧标",
            "欧标铝合金 紧靠组合构件 连接间距",
        ),
        inputs=(
            choice(
                "arrangement",
                (
                    "side_by_side: parts in contact or joined through packing plates by bolts or welds; star: two "
                    "angles corner to corner, joined by pairs of battens in two directions."
                ),
                "side_by_side",
                "star",
            ),
            positive("minimum_radius", "Smallest radius of gyration of one part or one angle.", "mm", "i_min"),
            positive("length", "Length of the member.", "mm", "L"),
            positive(
                "spacing", "Actual distance between the centres of neighbouring connections.", "mm", "s", required=False
            ),
            positive(
                "radius_0",
                (
                    "Star of unequal angles: radius of gyration of the pair about the 0-0 axis, parallel to the "
                    "longer legs in figure 6.21."
                ),
                "mm",
                "i_0",
                required=False,
            ),
        ),
        outputs=(
            Output("spacing_limit", "Largest distance between connections.", "mm", "s_max"),
            Output("spaces_needed", "Fewest equal spaces over the length.", "1", "n"),
            Output("even_spacing", "Distance between connections with that number of spaces.", "mm", "s_n"),
            Output("utilization", "Actual over largest distance; at most 1.", "1", "U"),
            Output("radius_y", "Radius of gyration for buckling about the y axis.", "mm", "i_y"),
        ),
        formulas=(
            "s_max = 15·i_min (side_by_side), 70·i_min (star)",
            "n = L/s_max, rounded up; s_n = L/n",
            "U = s/s_max",
            "star of unequal angles: i_y = 0.87·i_0",
        ),
        assumptions=(
            "There is a connection at both ends of the member.",
            ("With U ≤ 1 the pair buckles as one member, and no extra slenderness for shear is needed."),
        ),
        limitations=(
            EN_NOTE,
            "The connections must still carry the shear force of a battened member (A-2502).",
            "This does not check the strength of the member: go on with A-2203.",
        ),
        sources=(en1999("6.4.4 and table 6.10", "Closely spaced built-up members."),),
        related=(
            "mechanical/A-2502",
            "mechanical/A-2203",
            "mechanical/A-2501",
        ),
        formula=_formula,
    )
)
