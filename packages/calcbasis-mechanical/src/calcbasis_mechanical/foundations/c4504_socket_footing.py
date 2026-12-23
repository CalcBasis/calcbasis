"""mechanical/C-4504 — Socket footing for a precast column (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive, zero

CALC_ID = "mechanical/C-4504"

# up to this side of the column: smallest base, smallest wall in mm
_WALLS = (
    (500.0, 150.0, 150.0),
    (800.0, 200.0, 200.0),
    (1000.0, 200.0, 300.0),
    (1500.0, 250.0, 350.0),
    (2000.0, 300.0, 400.0),
)


def _formula(v, ctx):
    side, across = v["column_depth"], v["column_width"]
    if across > side:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_depth is the longer side of the column.",
            hint="Swap column_depth and column_width.",
        )
    if side < 800.0:
        depth = side
    elif side <= 1000.0:
        depth = max(0.9 * side, 800.0)
    else:
        depth = max(0.8 * side, 1000.0)
    table = depth
    depth = max(depth, v["anchorage_length"])
    _, base, least = next(row for row in _WALLS if side < row[0] or row is _WALLS[-1])
    wall = v["wall_thickness"] if v["wall_thickness"] is not None else least
    result = {
        "insertion_depth": depth,
        "table_depth": table,
        "socket_depth": depth + 50.0,
        "base_thickness": base,
        "wall_minimum": least,
        "opening_depth": side + 150.0,
        "opening_width": across + 150.0,
        "footing_height": depth + 50.0 + base,
        "outer_depth": side + 150.0 + 2.0 * wall,
        "outer_width": across + 150.0 + 2.0 * wall,
    }
    if wall < least * (1.0 - 1e-9):
        ctx.warn("wall_too_thin", f"The wall of the socket needs at least {least:g} mm.")
    if v["wall_height"] is not None:
        ratio = wall / v["wall_height"]
        small = v["eccentricity"] == "small"
        result["wall_ratio"] = ratio
        if ratio >= (0.65 if small else 0.75) * (1.0 - 1e-9):
            result["wall_case"] = 1.0
        elif small and ratio >= 0.5 * (1.0 - 1e-9):
            result["wall_case"] = 2.0
            result["ring_bar"] = 8.0 if side < 1000.0 else 10.0 if side < 1500.0 else 12.0
        else:
            result["wall_case"] = 3.0
            ctx.warn("design_wall", "The wall is too slender for rules of thumb. Calculate its bars.")
    if v["eccentricity"] == "large":
        ctx.warn("large_eccentricity", "If the eccentricity is above twice the column side, make the column go deeper.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Socket footing for a precast column (GB 50007)",
        version="1.0.0",
        summary="How deep a precast column goes into its socket, the thickness of the base and the walls of the socket, and whether the walls need bars, to GB 50007-2011, 8.2.4.",
        keywords=(
            "socket footing",
            "pocket foundation",
            "precast column",
            "embedment depth",
            "杯口基础",
            "杯底厚度",
            "杯壁厚度",
            "插入深度",
            "预制柱",
            "GB 50007",
        ),
        inputs=(
            positive(
                "column_depth",
                "Longer side of the column.",
                "mm",
                "h",
                hard_max=2000.0,
                range_reason="the tables end at 2000 mm",
            ),
            positive("column_width", "Shorter side of the column.", "mm", "b"),
            Param(
                "eccentricity",
                "Compression with small eccentricity (or none), or with large eccentricity.",
                kind="choice",
                choices=("small", "large"),
            ),
            zero(
                "anchorage_length",
                "Anchorage length of the column bars, from mechanical/C-1411 or C-4507.",
                "mm",
                "l_a",
                "only the table decides the depth",
            ),
            positive(
                "wall_thickness",
                "Thickness of the socket wall at the top. Without it, the smallest value.",
                "mm",
                "t",
                False,
            ),
            positive(
                "wall_height",
                "Height of the upright part of the socket wall, to see if it needs bars.",
                "mm",
                "h_2",
                False,
            ),
        ),
        outputs=(
            Output("insertion_depth", "Depth that the column goes into the socket.", "mm", "h_1"),
            Output("table_depth", "The same from the table alone.", "mm", "h_t"),
            Output("socket_depth", "Depth of the socket, with 50 mm of fine concrete below the column.", "mm", "h_s"),
            Output("base_thickness", "Smallest thickness below the socket.", "mm", "a_1"),
            Output("wall_minimum", "Smallest thickness of the wall.", "mm", "t_min"),
            Output("opening_depth", "Opening at the top along the longer side.", "mm", "h_o"),
            Output("opening_width", "Opening at the top along the shorter side.", "mm", "b_o"),
            Output("footing_height", "Smallest height of the footing.", "mm", "H"),
            Output("outer_depth", "Outer size of the socket along the longer side.", "mm", "h_e"),
            Output("outer_width", "Outer size along the shorter side.", "mm", "b_e"),
            Output("wall_ratio", "Thickness over height of the wall.", "1", "r_t"),
            Output(
                "wall_case",
                "1: no bars in the wall. 2: two bars on each side at the top. 3: calculate the bars.",
                "1",
                "m",
            ),
            Output("ring_bar", "Smallest diameter of these bars in case 2.", "mm", "d_r"),
        ),
        formulas=(
            "h_t = h below 800 mm, max(0.9·h, 800) to 1000 mm, max(0.8·h, 1000) above",
            "h_1 = max(h_t, l_a), h_s = h_1 + 50 mm",
            "a_1 = 150, 200, 200, 250, 300 mm for h from 0, 500, 800, 1000, 1500 mm",
            "t_min = 150, 200, 300, 350, 400 mm for the same ranges of h",
            "h_o = h + 150 mm, b_o = b + 150 mm, H = h_s + a_1",
            "r_t = t/h_2; m = 1 from 0.65 (small) or 0.75 (large), 2 from 0.5 (small), else 3",
        ),
        assumptions=(
            "The column has a rectangular or I section.",
            "75 mm are left free on each side at the top.",
        ),
        limitations=(
            SCOPE,
            "Columns with two legs go in deeper by their own rule in Table 8.2.4-1.",
            "Below 500 mm the table allows up to 1.2·h. The column must also stand safely while it is lifted in.",
            "The footing outside the socket must be at least as thick as the base of the socket.",
            "Punching and bending of the footing are separate checks, see mechanical/C-4101 and C-4103.",
        ),
        sources=(gb50007("8.2.4, Tables 8.2.4-1 to 8.2.4-3", "Precast columns in sockets."),),
        related=(
            "mechanical/C-4507",
            "mechanical/C-1411",
            "mechanical/C-4101",
            "mechanical/C-4106",
        ),
        formula=_formula,
    )
)
