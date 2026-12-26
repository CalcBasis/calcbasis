"""mechanical/J-2412 — chases and recesses in masonry walls (EN 1996-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, scope_error, wrong

CALC_ID = "mechanical/J-2412"


_ROWS = (  # recommended tables of 8.6.2 and 8.6.3: thickness up to; width of a cut chase; least remaining
    # thickness of a built one; depth of a level chase of any length, and of one up to 1250 mm, all in mm
    (115.0, 100.0, 70.0, 0.0, 0.0),
    (175.0, 125.0, 90.0, 0.0, 15.0),
    (225.0, 150.0, 140.0, 10.0, 20.0),
    (300.0, 175.0, 175.0, 15.0, 25.0),
    (math.inf, 200.0, 215.0, 20.0, 30.0),
)


def _limits(v) -> tuple[float, float]:
    """Largest depth and width of the chase."""
    wall, kind = v["wall_thickness"], v["chase"]
    _, width, left, long, short = next(row for row in _ROWS if wall <= row[0])
    if kind == "vertical_built":
        return wall - left, 300.0
    if kind == "vertical_cut":
        return (80.0, 120.0) if v["low"] == "yes" and wall >= 225.0 else (30.0, width)
    depth = short if v["length"] is not None and v["length"] <= 1250.0 * (1.0 + 1e-9) else long
    if v["machine_cut"] == "yes" and wall > 175.0:
        depth += 10.0
    return depth, (wall - v["depth"]) / 2.0


def _formula(v, ctx):
    wall, depth, width = v["wall_thickness"], v["depth"], v["width"]
    if wall < 85.0:
        raise scope_error(CALC_ID, "the tables start at walls of 85 mm.", "Leave a thinner wall without chases.")
    if depth >= wall:
        raise wrong(CALC_ID, "the chase is as deep as the wall.", "Check depth and wall_thickness.")
    most, widest = _limits(v)
    use = [width / widest]
    if v["opening_distance"] is not None:
        use.append((500.0 if v["chase"] == "horizontal" else 225.0) / v["opening_distance"])
    if v["total_width"] is not None:
        if v["wall_length"] is None:
            raise wrong(CALC_ID, "total_width needs wall_length.", "Give both or neither.")
        use.append(v["total_width"] / (130.0 * v["wall_length"]))
    if most > 0.0:
        use.append(depth / most)
    good = most > 0.0 and max(use) <= 1.0 + 1e-9
    if not good:
        ctx.warn("calculate", "The chase breaks a rule. Check the wall with the section that is left.")
    out = {"allowed": 1.0 if good else 0.0, "max_depth": most, "max_width": widest, "remaining": wall - depth}
    if most > 0.0:
        out["utilization"] = max(use)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chases and recesses in masonry walls (EN 1996-1-1)",
        version="1.0.0",
        summary="Largest depth and width of a chase for pipes or cables that a masonry wall may have without a calculation, upright or level, cut afterwards or built in.",
        keywords=(
            "chase",
            "recess",
            "slot for cables",
            "wall chase depth",
            "pipes in walls",
            "开槽",
            "剔槽",
            "留槽",
            "壁龛",
            "管线槽",
            "水平槽",
            "墙上剔槽",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "chase",
                "vertical_cut: upright, cut into the finished wall. vertical_built: upright, left open while the wall is built. horizontal: level or sloping.",
                kind="choice",
                choices=("vertical_cut", "vertical_built", "horizontal"),
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "depth",
                "Depth of the chase with any hole reached.",
                unit="mm",
                symbol="t_ch",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the chase.", unit="mm", symbol="b_ch", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of a level or sloping chase. Leave it out for a longer one.",
                unit="mm",
                symbol="l_ch",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "low",
                "yes: an upright cut chase that ends within a third of the storey height above the floor.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="chase over the height of the wall",
            ),
            Param(
                "machine_cut",
                "yes: cut by a machine to an exact depth.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="cut by hand",
            ),
            Param(
                "opening_distance",
                "Distance to the next opening or chase.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_width",
                "Sum of the widths of all upright chases in the wall.",
                unit="mm",
                symbol="b_tot",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_length",
                "Length of the wall, with total_width.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("allowed", "1 when the chase needs no calculation, 0 when it does.", "1", "k_ok"),
            Output("max_depth", "Largest depth without a calculation.", "mm", "t_max"),
            Output("max_width", "Largest width without a calculation.", "mm", "b_max"),
            Output("remaining", "Wall thickness that is left behind the chase.", "mm", "t_r"),
            Output(
                "utilization", "Largest ratio of a size to its limit; left out when the depth limit is zero.", "1", "u"
            ),
        ),
        formulas=(
            "t_r = t − t_ch",
            "t_ch ≤ t_max, b_ch ≤ b_max",
            "horizontal: b_max = (t − t_ch)/2",
            "b_tot ≤ 0.13·L",
        ),
        assumptions=(
            "A wall between two thicknesses of the tables uses the row of the next thicker range, so 115.5 mm counts as 116 to 175 mm.",
            "A built chase may be as deep as the least remaining thickness of the table lets it be.",
        ),
        limitations=(
            EC_SCOPE,
            "A level chase must lie within an eighth of the clear height from a floor, and the load there must act less than t/3 off the centre.",
            "Two built recesses need a distance of twice the wider one, and two short level chases one of twice the longer one.",
            "Fire, sound and the stability of thin remaining walls are not covered.",
        ),
        sources=(
            en1996(
                "8.6.2, 8.6.3", "Recommended sizes of chases and recesses that need no calculation, with notes 1 to 5."
            ),
        ),
        related=(
            "mechanical/J-2401",
            "mechanical/J-2402",
            "mechanical/J-2411",
        ),
        formula=_formula,
    )
)
