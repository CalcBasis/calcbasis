"""mechanical/J-2101 — local compression of masonry under an even load (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BEARING_MASONRY, SCOPE, STRENGTH, gb50003, missing, spread_factor, wrong

CALC_ID = "mechanical/J-2101"


_LIMIT = {"inside": 2.5, "wall_middle": 2.0, "corner": 1.5, "wall_end": 1.25}


def _formula(v, ctx):
    place, a, b, h = v["position"], v["load_length"], v["load_width"], v["wall_thickness"]
    if place == "wall_end":
        if b is not None:
            raise wrong(CALC_ID, "at the end of a wall the load covers its whole thickness.", "Leave out load_width.")
        b = h
    elif b is None:
        raise missing(CALC_ID, "the loaded area needs its second side.", "Give load_width.")
    if (place == "inside" and b > h) or (place == "wall_middle" and a > h):
        raise wrong(
            CALC_ID, "the loaded area is wider than the wall is thick.", "Check which side lies across the wall."
        )
    if place != "corner" and v["second_thickness"] is not None:
        raise wrong(CALC_ID, "second_thickness belongs to a corner.", "Leave it out.")
    if place != "inside" and v["edge_distance"] is not None:
        raise wrong(CALC_ID, "edge_distance belongs to a load inside a wall.", "Leave it out.")
    if place == "inside":
        if v["edge_distance"] is None:
            raise missing(CALC_ID, "a load inside a wall needs its distance to the end.", "Give edge_distance.")
        around = (a + min(v["edge_distance"], h) + h) * h
    elif place == "wall_middle":
        around = (b + 2.0 * h) * h
    elif place == "corner":
        other = v["second_thickness"]
        if other is None:
            raise missing(CALC_ID, "a corner needs the thickness of the second wall.", "Give second_thickness.")
        if a > other or b > h:
            raise wrong(CALC_ID, "the loaded area reaches out of the corner.", "a is at most h_1 and b at most h.")
        around = (a + h) * h + (b + other - h) * other
    else:
        around = (a + h) * h
    loaded = a * b
    factor = spread_factor(around / loaded, _LIMIT[place], v["masonry"])
    capacity = factor * v["strength"] * loaded / 1000.0
    used = v["force"] / capacity
    if used > 1.0:
        ctx.warn("overloaded", "The load is above what the area carries. Spread it with a pad (mechanical/J-2103).")
    return {
        "capacity": capacity,
        "utilization": used,
        "strength_factor": factor,
        "loaded_area": loaded,
        "influence_area": around,
        "area_ratio": around / loaded,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Local compression of masonry under an even load (GB 50003)",
        version="1.0.0",
        summary="Load that a small area of masonry carries, with the raised strength from the masonry around it, for a load inside a section, at the middle of a wall, at a corner and at the end of a wall.",
        keywords=(
            "local compression",
            "bearing pressure",
            "concentrated load",
            "strength increase factor",
            "masonry bearing",
            "局部受压",
            "局部均匀受压",
            "局部抗压强度提高系数",
            "影响面积A0",
            "集中荷载",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "force",
                "Design load on the small area.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "inside: masonry on all sides, as below a post on a pier. wall_middle: at one face of a wall. corner: where two walls meet. wall_end: at the end of a wall over its whole thickness.",
                kind="choice",
                choices=("inside", "wall_middle", "corner", "wall_end"),
            ),
            Param(
                "load_length",
                "Side a of the loaded area. inside, corner and wall_end: along the wall. wall_middle: across it.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_width",
                "Side b of the loaded area. inside: across the wall. wall_middle: along it. corner: along the second wall. Leave it out for wall_end.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall, or shorter side of the pier.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_thickness",
                "Thickness of the second wall at a corner.",
                unit="mm",
                symbol="h_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "inside: distance from the loaded area to the nearer end of the wall. More than h counts as h.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            STRENGTH,
            BEARING_MASONRY,
        ),
        outputs=(
            Output("capacity", "Load that the area carries.", "kN", "N_u"),
            Output("utilization", "Load over the load that the area carries.", "1", "u"),
            Output("strength_factor", "Factor by which the masonry around raises the strength.", "1", "γ"),
            Output("loaded_area", "Loaded area.", "mm**2", "A_l"),
            Output("influence_area", "Area of masonry that helps.", "mm**2", "A_0"),
            Output("area_ratio", "Ratio of the two areas.", "1", "r_A"),
        ),
        formulas=(
            "N_l ≤ N_u = γ·f·A_l",
            "γ = 1 + 0.35·√(A_0/A_l − 1)",
            "inside: A_0 = (a + c + h)·h, γ ≤ 2.5; wall_middle: (b + 2·h)·h, γ ≤ 2.0",
            "corner: A_0 = (a + h)·h + (b + h_1 − h)·h_1, γ ≤ 1.5; wall_end: (a + h)·h, γ ≤ 1.25",
            "grouted_block: γ ≤ 1.5; open_block and open_perforated: γ = 1.0",
        ),
        assumptions=(
            "The load is spread evenly over the area.",
            "The strength is used without the factor for small sections, as the code allows here.",
            "At a corner the loaded area lies within the square where the two walls cross.",
        ),
        limitations=(
            SCOPE,
            "Below the end of a beam the pressure is not even; use mechanical/J-2102.",
            "The whole wall below must be checked as well (mechanical/J-2001).",
        ),
        sources=(
            gb50003("5.2.1 to 5.2.3", "Eq. 5.2.1 and 5.2.2, the areas of Fig. 5.2.2 and the limits of the factor."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-2001",
            "mechanical/J-2102",
            "mechanical/J-2103",
        ),
        formula=_formula,
    )
)
