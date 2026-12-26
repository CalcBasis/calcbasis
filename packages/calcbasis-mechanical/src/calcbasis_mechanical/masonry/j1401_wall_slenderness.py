"""mechanical/J-1401 — slenderness check of masonry walls and columns (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, gb55007, missing, scope_error, wrong

CALC_ID = "mechanical/J-1401"


_PERMITTED = {"M2.5": (22.0, 15.0), "M5": (24.0, 16.0), "M7.5_or_more": (26.0, 17.0)}


def _formula(v, ctx):
    wall = v["member"] == "wall"
    column = 0 if wall else 1
    kind = v["masonry"]
    if not wall and (v["self_bearing"] == "yes" or v["opening_width"] is not None or v["wall_length"] is not None):
        raise wrong(CALC_ID, "partitions, openings and the length s belong to walls.", "Leave them out for a column.")
    if v["free_top"] == "yes" and v["self_bearing"] == "no":
        raise wrong(
            CALC_ID, "free_top counts for self-bearing walls only.", "Set self_bearing to yes, or free_top to no."
        )
    if v["stage"] == "construction":
        limit = (14.0, 11.0)[column]
    else:
        limit = 30.0 - 9.0 * column if kind == "reinforced_block" else _PERMITTED[v["mortar"]][column]
        if kind == "rubble":
            limit *= 0.8
        elif kind == "faced":
            limit = min(1.2 * limit, 28.0)
        if v["upper_part"] == "yes":
            limit *= 1.3
    h = v["thickness"]
    partition = 1.0
    if v["self_bearing"] == "yes" and h <= 240.0:
        if h < 90.0:
            raise scope_error(
                CALC_ID,
                "the code has no factor for walls below 90 mm.",
                "A wall plastered on both sides with mortar of M10 or more to at least 90 mm counts as 90 mm.",
            )
        partition = (1.2 + 0.3 * (240.0 - h) / 150.0) * (1.3 if v["free_top"] == "yes" else 1.0)
    opening = 1.0
    if v["opening_width"] is not None:
        if v["wall_length"] is None:
            raise missing(CALC_ID, "openings need the length of wall that they are in.", "Give wall_length.")
        if v["opening_width"] >= v["wall_length"]:
            raise wrong(CALC_ID, "the openings are as wide as the wall.", "Check opening_width and wall_length.")
        ratio = v["opening_height_ratio"]
        if ratio is not None and ratio >= 0.8:
            raise scope_error(
                CALC_ID,
                "openings of 4/5 of the height or more cut the wall into piers.",
                "Check each pier on its own, without openings.",
            )
        if ratio is None or ratio > 0.2:
            opening = max(1.0 - 0.4 * v["opening_width"] / v["wall_length"], 0.7)
    slender = 1000.0 * v["effective_height"] / h
    allowed = partition * opening * limit
    out = {
        "slenderness": slender,
        "limit": allowed,
        "utilization": slender / allowed,
        "table_limit": limit,
        "partition_factor": partition,
        "opening_factor": opening,
    }
    if wall:
        out["free_length"] = allowed * h / 1000.0
    if slender > allowed:
        if wall and v["wall_length"] is not None and v["wall_length"] <= out["free_length"]:
            ctx.warn(
                "held_by_sides",
                "The wall is above the limit, but its sides are so close that no limit applies to its height.",
            )
        else:
            ctx.warn(
                "too_slender",
                "The ratio is above the permitted one. Use a thicker wall, a stronger mortar or closer supports.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness check of masonry walls and columns (GB 50003)",
        version="1.0.0",
        summary="Ratio of effective height to thickness of a masonry wall or column against the permitted ratio, with the factors for partition walls, walls with a free top, openings, rubble, faced masonry, and fresh masonry during building.",
        keywords=(
            "slenderness ratio",
            "height to thickness ratio",
            "masonry wall",
            "partition wall",
            "openings",
            "permitted slenderness",
            "高厚比",
            "高厚比验算",
            "允许高厚比",
            "自承重墙",
            "门窗洞口",
            "修正系数",
            "隔墙",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param("member", "wall or column.", kind="choice", choices=("wall", "column")),
            Param(
                "effective_height",
                "Effective height, from mechanical/J-1403.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the wall, or side of the column in the direction of the check.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry",
                "plain: masonry without bars. rubble: undressed stone. faced: brick masonry with a layer of reinforced concrete or mortar. reinforced_block: grouted blocks with bars.",
                kind="choice",
                choices=("plain", "rubble", "faced", "reinforced_block"),
                required=False,
                default="plain",
                default_reason="the usual wall",
            ),
            Param(
                "mortar",
                "Grade of the mortar, M, Mb or Ms.",
                kind="choice",
                choices=("M7.5_or_more", "M5", "M2.5"),
                default="M5",
                default_reason="least mortar of GB 55007 for fired bricks",
            ),
            Param(
                "self_bearing",
                "yes: a wall that carries only its own weight.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a bearing wall",
            ),
            Param(
                "free_top",
                "yes: self-bearing wall with a free upper edge.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="held at the top",
            ),
            Param(
                "opening_width",
                "Total width of doors and windows within the length s.",
                unit="m",
                symbol="b_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wall_length",
                "Distance between the cross walls or pilasters that hold the wall.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_height_ratio",
                "Height of the openings over the height of the wall.",
                symbol="r_h",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "upper_part",
                "yes: upper part of a column whose section changes with the height.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="constant section",
            ),
            Param(
                "stage",
                "construction: the mortar is still fresh.",
                kind="choice",
                choices=("service", "construction"),
                required=False,
                default="service",
                default_reason="the finished wall",
            ),
        ),
        outputs=(
            Output("slenderness", "Ratio of effective height to thickness.", "1", "β"),
            Output("limit", "Permitted ratio with all factors.", "1", "β_lim"),
            Output("utilization", "Ratio over its limit.", "1", "u"),
            Output("table_limit", "Permitted ratio before the factors for partitions and openings.", "1", "β_p"),
            Output("partition_factor", "Factor for self-bearing walls.", "1", "μ_1"),
            Output("opening_factor", "Factor for openings.", "1", "μ_2"),
            Output(
                "free_length", "A wall held at both sides within this length needs no limit of its height.", "m", "s_f"
            ),
        ),
        formulas=(
            "β = H_0/h ≤ β_lim = μ_1·μ_2·β_p",
            "β_p for walls, columns: M2.5 22, 15; M5 24, 16; M7.5 and more 26, 17; reinforced block 30, 21; fresh mortar 14, 11",
            "rubble 0.8·β_p, faced 1.2·β_p ≤ 28, upper part of a column 1.3·β_p",
            "μ_1 = 1.2 + 0.3·(240 − h)/150 for self-bearing walls from 90 to 240 mm, times 1.3 with a free top, else 1.0",
            "μ_2 = 1 − 0.4·b_s/s ≥ 0.7, 1.0 for r_h ≤ 0.2",
            "s_f = β_lim·h",
        ),
        assumptions=(
            "During building the ratios of 14 and 11 replace the whole table, also for rubble and faced masonry.",
        ),
        limitations=(
            SCOPE,
            "This is a rule for stability and good practice. The strength under load is a separate check (mechanical/J-2001).",
            "Walls with pilasters or concrete columns in them are in mechanical/J-1402.",
        ),
        sources=(
            gb50003(
                "6.1.1, 6.1.3, 6.1.4",
                "Eq. 6.1.1 and 6.1.4, Table 6.1.1 with its notes, and the factors for partitions.",
            ),
            gb55007("4.1.3", "Asks for this check for all walls and columns."),
        ),
        related=(
            "mechanical/J-1402",
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-1301",
        ),
        formula=_formula,
    )
)
