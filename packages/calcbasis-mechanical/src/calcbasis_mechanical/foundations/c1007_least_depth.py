"""mechanical/C-1007 — Least depth of a foundation (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj6, positive

CALC_ID = "mechanical/C-1007"


def _formula(v, ctx):
    general = 0.5 if v["ground"] == "soil" else 0.0
    needs = {"general_depth": general}
    height, kind = v["building_height"], v["foundation"]
    if v["earthquake_area"] == "yes" and v["ground"] == "soil" and kind != "footing":
        if height is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a raft or box in an earthquake area needs building_height.",
                hint="Measure it from the ground to the main roof.",
            )
        needs["height_depth"] = height / (15.0 if kind == "raft_or_box" else 18.0)
    elif kind != "footing" and v["ground"] == "rock":
        ctx.warn(
            "check_sliding",
            "On rock no share of the height is asked for, but a tall building must be safe against sliding.",
        )
    if v["frost_depth"] is not None:
        needs["frost_need"] = v["frost_depth"]
    least = max(needs.values())
    result = {"least_depth": least, **needs}
    depth = v["depth"]
    if depth is not None:
        result["margin"] = depth - least
        if depth < least * (1.0 - 1e-9):
            ctx.warn("too_shallow", f"The base should lie at least {least:.4g} m deep.")
    neighbour = v["neighbour_depth"]
    if neighbour is not None:
        below = max(depth if depth is not None else least, least) - neighbour
        result["below_neighbour"] = max(below, 0.0)
        if below > 1e-9:
            ctx.warn(
                "below_neighbour",
                f"The new base lies {below:.4g} m below the old one. Keep a clear distance, or support the old footing (5.1.6).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least depth of a foundation (GB 50007)",
        version="1.0.0",
        summary="Smallest depth of the base from the general limit, the height of the building in an earthquake area and the frost, and a note when it goes below the neighbour's footing.",
        keywords=(
            "embedment depth",
            "foundation depth",
            "minimum depth of footing",
            "tall building",
            "neighbouring building",
            "基础埋深",
            "埋置深度",
            "高层建筑埋深",
            "相邻基础",
            "GB 50007",
        ),
        inputs=(
            Param(
                "foundation",
                "Kind of foundation. For piles under a raft or box, the depth is that of the cap, without the piles.",
                kind="choice",
                choices=("footing", "raft_or_box", "piled_raft_or_box"),
            ),
            Param(
                "ground",
                "Ground below the base.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="most buildings stand on soil",
            ),
            Param(
                "earthquake_area",
                "Whether the site is in an area with earthquake design.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="most of China has earthquake design, and it is the safe side",
            ),
            positive("building_height", "Height of the building above the ground.", "m", "H_g", False),
            positive("frost_depth", "Depth that the frost asks for, from C-1008.", "m", "d_f", False),
            positive("depth", "Depth of the base that is planned.", "m", "d", False),
            positive("neighbour_depth", "Depth of the base of the building next to it.", "m", "d_n", False),
        ),
        outputs=(
            Output("least_depth", "Smallest depth of the base.", "m", "d_min"),
            Output("general_depth", "General limit on soil.", "m", "d_1"),
            Output("height_depth", "Limit from the height of the building.", "m", "d_2"),
            Output("frost_need", "Limit from the frost.", "m", "d_3"),
            Output("margin", "Planned depth less the smallest depth.", "m", "m_d"),
            Output("below_neighbour", "How far the new base lies below the old one.", "m", "d_b"),
        ),
        formulas=(
            "d_1 = 0.5 m on soil, 0 on rock",
            "d_2 = H_g/15 for a raft or box, H_g/18 with piles",
            "d_3 = d_f",
            "d_min = max(d_1, d_2, d_3), m_d = d − d_min",
            "d_b = max(d, d_min) − d_n ≥ 0",
        ),
        assumptions=("Depths are measured from the finished ground outside.",),
        limitations=(
            SCOPE,
            "Bearing capacity, settlement, sliding and overturning can ask for more depth.",
            "The base should lie above the water table if possible (5.1.5).",
        ),
        sources=(
            gb50007("5.1.2 to 5.1.6", "Depth of the base."),
            jgj6("5.2.3", "Depth of rafts and boxes in earthquake areas."),
        ),
        related=(
            "mechanical/C-1008",
            "mechanical/C-2402",
            "mechanical/C-2401",
        ),
        formula=_formula,
    )
)
