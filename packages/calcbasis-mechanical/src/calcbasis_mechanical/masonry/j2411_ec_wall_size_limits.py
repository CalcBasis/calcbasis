"""mechanical/J-2411 — largest height and length of a wall for its thickness (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, en1996_3, missing, scope_error

CALC_ID = "mechanical/J-2411"


# Figures F.1 to F.3 as straight lines: l/t up to which the upper bound holds, that bound, then points (l/t, h/t)
_LINES = {
    "four": (30.0, 80.0, ((30.0, 70.0), (40.0, 50.0), (120.0, 30.0))),
    "one_side_free": (20.0, 70.0, ((20.0, 70.0), (60.0, 30.0), (120.0, 30.0))),
    "top_free": (40.0, 80.0, ((40.0, 60.0), (55.0, 20.0), (120.0, 15.0))),
}


def _limit(supports: str, ratio: float) -> float:
    if supports == "top_and_bottom":
        return 30.0
    plateau, bound, points = _LINES[supports]
    if ratio <= plateau * (1.0 + 1e-9):
        return bound
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    if supports == "top_free":
        raise scope_error(
            CALC_ID, "the figure stops at a length of 120 thicknesses.", "Add posts, or hold the top of the wall."
        )
    return 30.0


def _formula(v, ctx):
    thickness, height, length, supports = v["wall_thickness"], v["height"], v["length"], v["supports"]
    if supports != "top_and_bottom" and length is None:
        raise missing(CALC_ID, "a wall with side supports needs its length.", "Give length.")
    inner = v["use"] == "inner_wall"
    if thickness < (50.0 if inner else 100.0) * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "the wall is thinner than 100 mm, or 50 mm for an inner wall.", "Check the wall in bending."
        )
    if inner and (height > 6.0 * (1.0 + 1e-9) or (length or 0.0) > 12.0 * (1.0 + 1e-9)):
        raise scope_error(CALC_ID, "inner walls may be up to 6 m high and 12 m long.", "Add posts or beams.")
    ratio = 1000.0 * (length or 0.0) / thickness
    limit = _limit(supports, ratio)
    most = limit * thickness / 1000.0
    if height > most * (1.0 + 1e-9):
        ctx.warn("too_high", "The wall is higher than its thickness and length allow.")
    out = {
        "utilization": height / most,
        "largest_height": most,
        "height_ratio": 1000.0 * height / thickness,
        "limit": limit,
    }
    return out if length is None else out | {"length_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Largest height and length of a wall for its thickness (Eurocode 6)",
        version="1.0.0",
        summary="Largest height of a masonry wall for its length, thickness and supports, for serviceability or for light inner walls.",
        keywords=(
            "limiting height to thickness",
            "length to thickness ratio",
            "Annex F",
            "partition wall size",
            "non-loadbearing wall",
            "高厚比限值",
            "长厚比限值",
            "隔墙最大尺寸",
            "附录F",
            "非承重墙",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "use",
                "serviceability: any wall under lateral load, Annex F of EN 1996-1-1. inner_wall: a light inner wall without vertical load, Annex B of EN 1996-3.",
                kind="choice",
                choices=("serviceability", "inner_wall"),
            ),
            Param(
                "supports",
                "Edges that are held. four: all. one_side_free: bottom, top and one side. top_free: bottom and both sides. top_and_bottom: no side.",
                kind="choice",
                choices=("four", "one_side_free", "top_free", "top_and_bottom"),
            ),
            Param("height", "Clear height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall. Not needed without side supports.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness without plaster; for a cavity wall the effective thickness.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Height over the largest height. Allowed up to 1.", "1", "u"),
            Output("largest_height", "Largest height for this length and thickness.", "m", "h_max"),
            Output("height_ratio", "Height over thickness.", "1", "h/t"),
            Output("length_ratio", "Length over thickness.", "1", "l/t"),
            Output("limit", "Largest height over thickness.", "1", "r_h"),
        ),
        formulas=(
            "h ≤ h_max = r_h·t",
            "four edges: r_h = 80 for l/t ≤ 30, then 70, 50 at 40, 30 from 120",
            "one side free: r_h = 70 for l/t ≤ 20, 30 from l/t = 60",
            "top free: r_h = 80 for l/t ≤ 40, then 60, 20 at 55, 15 at 120",
            "top and bottom: r_h = 30",
        ),
        assumptions=(
            "The curves of the figures are read as straight lines between their corners.",
            "A free edge has no other support, such as a post or a bond beam.",
        ),
        limitations=(
            EC_SCOPE,
            "The strength needs its own check (mechanical/J-2404); this one only limits movement and cracks.",
            "inner_wall holds only for people and small furniture in rooms with few people, without wind, wall cabinets or heavy sanitary ware.",
            "A door divides the wall: treat its edge as free unless a post holds it.",
        ),
        sources=(
            en1996("Annex F", "Figures F.1 to F.3 and the limit of 30·t."),
            en1996_3("Annex B", "Conditions and Figure B.1 for inner walls without vertical load."),
        ),
        related=(
            "mechanical/J-2404",
            "mechanical/J-1401",
            "mechanical/J-2306",
        ),
        formula=_formula,
    )
)
