"""mechanical/R-9403 — Pipe rack beam in bending both ways (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    ALONG,
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    cube,
    gb50010,
    statics,
    stress_block,
    weak_concrete,
)
from ._column import solve

CALC_ID = "mechanical/R-9403"


def pressed_part(b, h, across, up, limit):
    """Area and centroid of the part of the section where across·x + up·y is above limit."""
    corners = ((-b / 2.0, -h / 2.0), (b / 2.0, -h / 2.0), (b / 2.0, h / 2.0), (-b / 2.0, h / 2.0))
    kept = []
    for i, (x1, y1) in enumerate(corners):
        x2, y2 = corners[(i + 1) % 4]
        one, two = across * x1 + up * y1 - limit, across * x2 + up * y2 - limit
        if one >= 0.0:
            kept.append((x1, y1))
        if one * two < 0.0:
            part = one / (one - two)
            kept.append((x1 + part * (x2 - x1), y1 + part * (y2 - y1)))
    area = first = second = 0.0
    for i, (x1, y1) in enumerate(kept):
        x2, y2 = kept[(i + 1) % len(kept)]
        cross = x1 * y2 - x2 * y1
        area += cross / 2.0
        first += (x1 + x2) * cross / 6.0
        second += (y1 + y2) * cross / 6.0
    return (area, first / area, second / area) if area > 1e-9 else (0.0, 0.0, 0.0)


def two_way_strength(b, h, bars, grade, steel, upright, sideways):
    """Strength along the direction of the two moments in N·mm, with pressed depth and angle of the neutral axis."""
    alpha, beta = stress_block(grade)
    stress = alpha * CONCRETE[grade][0]
    crush = 0.0033 - max(cube(grade) - 50.0, 0.0) * 1e-5
    _, fy, modulus = STEEL[steel]
    wanted = math.atan2(sideways, upright)

    def at(angle):
        across, up = math.sin(angle), math.cos(angle)
        edge = (b * across + h * up) / 2.0

        def forces(depth):
            area, x, y = pressed_part(b, h, across, up, edge - beta * depth)
            push, one, two = stress * area, stress * area * y, stress * area * x
            for bx, by, size in bars:
                strain = crush * (depth - edge + across * bx + up * by) / depth
                force = size * min(max(modulus * strain, -fy), fy)
                push += force
                one += force * by
                two += force * bx
            return push, one, two

        depth = solve(lambda d: forces(d)[0], 1e-3 * h, 2.0 * (b + h))
        _, one, two = forces(depth)
        return one, two, depth

    angle = 0.0
    if sideways > 0.0:
        angle = math.pi / 2.0
        if upright > 0.0:
            low, high = 0.0, math.pi / 2.0
            for _ in range(45):
                angle = (low + high) / 2.0
                one, two, _ = at(angle)
                if math.atan2(two, one) < wanted:
                    low = angle
                else:
                    high = angle
    one, two, depth = at(angle)
    return math.hypot(one, two), depth, angle


def _formula(v, ctx):
    b, h, edge = v["width"], v["height"], v["bar_edge"]
    if 2.0 * edge >= min(b, h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not fit into the section.",
            hint="bar_edge is measured from the face to the centre of a bar.",
        )
    size = math.pi * v["bar_diameter"] ** 2 / 4.0
    wide, high = b / 2.0 - edge, h / 2.0 - edge
    bars = []
    for count, level in ((int(v["bottom_bars"]), -high), (int(v["top_bars"]), high)):
        bars += [(-wide + 2.0 * wide * i / (count - 1), level, size) for i in range(count)]
    sides = int(v["side_bars"])
    for i in range(1, sides + 1):
        level = -high + 2.0 * high * i / (sides + 1)
        bars += [(-wide, level, size), (wide, level, size)]
    span = v["span"]
    even, point = (1.0 / 12.0, 1.0 / 8.0) if v["ends"] == "fixed" else (0.0, 0.0)
    lines, points = (v["vertical_load"], v["side_load"]), (v["vertical_point"], v["side_point"])
    if sum(lines) + sum(points) <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the beam has no load.", hint="Give at least the weight of beam and pipes."
        )
    end = [even * q * span**2 + point * p * span for q, p in zip(lines, points, strict=True)]
    middle = [q * span**2 / 8.0 + p * span / 4.0 - m for q, p, m in zip(lines, points, end, strict=True)]
    strength, depth, angle = two_way_strength(b, h, bars, v["concrete"], v["steel"], *(m * 1e6 for m in middle))
    use = 100.0 * math.hypot(*middle) * 1e6 / strength
    result = {
        "middle_moment": middle[0],
        "middle_side_moment": middle[1],
        "middle_strength": strength / 1e6,
        "middle_utilization": use,
        "pressed_depth": depth,
        "axis_angle": math.degrees(angle),
        "end_shear": lines[0] * span / 2.0 + points[0] / 2.0,
        "end_side_shear": lines[1] * span / 2.0 + points[1] / 2.0,
        "bar_area": size * len(bars),
    }
    if v["ends"] == "fixed":
        turned = [(x, -y, a) for x, y, a in bars]
        at_end, _, _ = two_way_strength(b, h, turned, v["concrete"], v["steel"], *(m * 1e6 for m in end))
        part = 100.0 * math.hypot(*end) * 1e6 / at_end
        result.update(
            {"end_moment": end[0], "end_side_moment": end[1], "end_strength": at_end / 1e6, "end_utilization": part}
        )
        use = max(use, part)
    result["utilization"] = use
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", "The moments are above the strength of the section.")
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pipe rack beam in bending both ways (GB/T 50010)",
        version="1.0.0",
        summary="Moments of a concrete pipe rack beam from weight and from the horizontal push of the pipes, and its strength in bending both ways with a sloping neutral axis, to GB/T 50010, 6.2.",
        keywords=(
            "pipe rack",
            "pipe bridge",
            "biaxial bending",
            "two-way bending",
            "horizontal pipe force",
            "cross beam",
            "管廊",
            "管架横梁",
            "双向受弯",
            "管道推力",
            "斜弯曲",
            "GB 50010",
        ),
        inputs=(
            positive("span", "Span between the columns.", "m", "l_0"),
            Param(
                "ends",
                "hinged, or fixed in the columns both upright and sideways.",
                kind="choice",
                choices=("hinged", "fixed"),
            ),
            not_negative("vertical_load", "Design load down along the beam, with its own weight.", "kN/m", "q_v"),
            not_negative(
                "side_load", "Design horizontal load along the beam from friction, wind and pipes.", "kN/m", "q_h"
            ),
            zero("vertical_point", "Design point load down in the middle.", "kN", "P_v", "no point load"),
            zero(
                "side_point",
                "Design horizontal point load in the middle, for example from a pipe stop.",
                "kN",
                "P_h",
                "no pipe stop",
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            positive("bar_diameter", "Diameter of all bars along the beam.", "mm", "d"),
            Param(
                "bottom_bars",
                "Bars in the bottom row with the two corners.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=2,
            ),
            Param(
                "top_bars", "Bars in the top row with the two corners.", whole=True, unit="1", symbol="n_t", hard_min=2
            ),
            Param(
                "side_bars",
                "Bars at each side between the two rows.",
                whole=True,
                unit="1",
                symbol="n_s",
                hard_min=0,
                default=0,
                default_reason="none",
            ),
            positive("bar_edge", "From the face to the centre of the bars.", "mm", "a_s"),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "percent", "η"),
            Output("middle_moment", "Upright moment in the middle.", "kN*m", "M_v"),
            Output("middle_side_moment", "Sideways moment in the middle.", "kN*m", "M_h"),
            Output("middle_strength", "Strength in the direction of both moments together.", "kN*m", "M_u"),
            Output("middle_utilization", "Utilization in the middle.", "percent", "η_m"),
            Output("end_moment", "fixed: upright moment at the ends.", "kN*m", "M_ve"),
            Output("end_side_moment", "fixed: sideways moment at the ends.", "kN*m", "M_he"),
            Output("end_strength", "fixed: strength at the ends.", "kN*m", "M_ue"),
            Output("end_utilization", "fixed: utilization at the ends.", "percent", "η_e"),
            Output("pressed_depth", "Depth of the pressed zone in the middle, across the neutral axis.", "mm", "x_c"),
            Output("axis_angle", "Slope of the neutral axis in the middle. 0 is level.", "deg", "θ"),
            Output("end_shear", "Upright shear force at the ends.", "kN", "V_v"),
            Output("end_side_shear", "Sideways shear force at the ends.", "kN", "V_h"),
            Output("bar_area", "Area of all bars.", "mm**2", "A_s"),
        ),
        formulas=(
            "Hinged: M_v = q_v·l_0²/8 + P_v·l_0/4, M_h in the same way with q_h and P_h",
            "Fixed: M_ve = q_v·l_0²/12 + P_v·l_0/8, M_v = q_v·l_0²/24 + P_v·l_0/8",
            "V_v = q_v·l_0/2 + P_v/2, V_h = q_h·l_0/2 + P_h/2",
            "Pressed corner at 0.0033, block of α_1·f_c over β_1·x_c across the neutral axis",
            "−f_y ≤ σ_s = E_s·ε_s ≤ f_y; x_c from Σσ_s·A_si + α_1·f_c·A_c = 0",
            "θ is the slope at which the two moments of the section stand like M_h to M_v",
            "M_u = √(M_uv² + M_uh²), η_m = √(M_v² + M_h²)/M_u, η = max(η_m, η_e)",
        ),
        assumptions=(
            ALONG,
            "Upright and sideways loads reach their largest values together.",
            "The beam does not twist. The horizontal force acts at the middle of the height.",
        ),
        limitations=(
            SCOPE,
            "The pipes push at the top of the beam. The twist from this must be checked with mechanical/R-2204 or R-2205.",
            "Shear in both directions is only given as forces.",
            "The axial force of the beam is not covered.",
            "GB/T 50010 has no simple formula for bending both ways without an axial force. This is its general method of 6.2.1 with the block of 6.2.6.",
        ),
        sources=(
            gb50010("6.2.1 and 6.2.6", "Plane sections and stress block."),
            statics,
        ),
        related=(
            "mechanical/R-2002",
            "mechanical/C-8604",
            "mechanical/R-2204",
        ),
        formula=_formula,
    )
)
