"""mechanical/J-3103 — load on a lintel from the masonry triangle (IS 1905)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905, missing, sp20

CALC_ID = "mechanical/J-3103"


def _formula(v, ctx):
    span, tip = v["span"], math.sqrt(3.0) / 2.0 * v["span"]
    weight = v["thickness"] / 1000.0 * v["unit_weight"]
    for load, place in (("floor_load", "floor_height"), ("point_load", "point_height")):
        if v[load] > 0.0 and v[place] is None:
            raise missing(CALC_ID, f"{load} needs {place}.", f"Give {place}.")
    arch = (
        v["shorter_side"] >= span / 2.0 * (1.0 - 1e-9)
        and v["opening_above"] == "no"
        and v["masonry_height"] >= (tip + 0.25) * (1.0 - 1e-9)
    )
    if arch:
        masonry = weight * span * tip / 2.0
        moment = masonry * span / 6.0
        floor = width = 0.0
        if v["floor_load"] > 0.0 and v["floor_height"] < tip:
            width = span * (1.0 - v["floor_height"] / tip)
            floor = v["floor_load"] * width
        moment += floor * (span / 4.0 - width / 8.0)
    else:
        ctx.warn("no_arch", "No arch can form here, so the lintel carries all masonry and floor load above it.")
        masonry, floor = weight * span * v["masonry_height"], v["floor_load"] * span
        moment = (masonry + floor) * span / 8.0
    shear, point = (masonry + floor) / 2.0, 0.0
    if v["point_load"] > 0.0 and (not arch or v["point_height"] < tip + 0.25):
        half = v["point_height"] * math.tan(math.radians(30.0))
        left = max(v["point_offset"] - half, -span / 2.0)
        right = min(v["point_offset"] + half, span / 2.0)
        if right > left:
            rate = v["point_load"] / (2.0 * half)
            point = rate * (right - left)
            shear += point * (0.5 + abs(left + right) / 2.0 / span)
            inner = sum((span * abs(x) - x * x) * (1 if x > 0 else -1) / 4.0 for x in (right, -left))
            moment += rate * inner
    return {
        "moment": moment,
        "shear": shear,
        "masonry_load": masonry,
        "floor_part": floor,
        "point_part": point,
        "arching": 1.0 if arch else 0.0,
        "least_bearing": max(90.0, 100.0 * span),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load on a lintel from the masonry triangle (IS 1905)",
        version="1.0.0",
        summary="Load, bending moment and shear of a lintel: the masonry in the equilateral triangle above it, the floor or point load within its reach, or the full load where no arch can form.",
        keywords=(
            "lintel load",
            "equilateral triangle",
            "arching action",
            "bearing length",
            "过梁荷载",
            "三角形荷载",
            "拱作用",
            "支承长度",
            "IS 1905",
            "SP 20",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("span", "Effective span of the lintel.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "masonry_height",
                "Height of the masonry above the lintel, up to the top of the wall in this storey.",
                unit="m",
                symbol="h_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "unit_weight",
                "Unit weight of the masonry.",
                unit="kN/m**3",
                symbol="γ_m",
                required=False,
                default=20.0,
                default_reason="brickwork with plaster",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shorter_side",
                "Shorter length of solid wall beside the opening.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_above",
                "yes: another opening lies within 0.25 m above the tip of the triangle.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="solid masonry above",
            ),
            Param(
                "floor_load",
                "Load of a floor on the wall.",
                unit="kN/m",
                symbol="w_f",
                required=False,
                default=0.0,
                default_reason="no floor",
                hard_min=0.0,
            ),
            Param(
                "floor_height",
                "Height of the floor above the lintel.",
                unit="m",
                symbol="h_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_load",
                "Point load above the lintel.",
                unit="kN",
                symbol="W_p",
                required=False,
                default=0.0,
                default_reason="no point load",
                hard_min=0.0,
            ),
            Param(
                "point_height",
                "Height of the point load above the lintel.",
                unit="m",
                symbol="h_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_offset",
                "Distance of the point load from the middle of the span.",
                unit="m",
                symbol="a_p",
                required=False,
                default=0.0,
                default_reason="above the middle",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moment", "Bending moment in the middle of the span.", "kN*m", "M"),
            Output("shear", "Larger reaction.", "kN", "V"),
            Output("masonry_load", "Weight of masonry that the lintel carries.", "kN", "W_m"),
            Output("floor_part", "Part of the floor load that the lintel carries.", "kN", "W_f"),
            Output("point_part", "Part of the point load that the lintel carries.", "kN", "W_q"),
            Output("arching", "1 when an arch can form above the lintel.", "1", "a_r"),
            Output("least_bearing", "Least bearing at each end.", "mm", "b_min"),
        ),
        formulas=(
            "W_m = (√3/4)·L²·t·γ_m under an arch, L·h_m·t·γ_m without",
            "W_f = w_f·L·(1 − h_f/(0.866·L)) under an arch",
            "M = W_m·L/6 for the triangle, W_m·L/8 for the full height",
            "b_min = max(90 mm, L/10)",
        ),
        assumptions=(
            "An arch forms when the solid wall on both sides is at least half the span long, and solid masonry reaches 0.25 m above the tip of the triangle.",
            "A point load spreads at 30° from the vertical, evenly over its width.",
            "Without an arch the lintel carries the full masonry and floor load, also where SP 20 would allow less.",
        ),
        limitations=(
            IS_SCOPE,
            "The load on a lintel cannot be known exactly; SP 20 calls these rules empirical.",
            "The weight of the lintel is not included. Keep it propped until the masonry has hardened.",
            "With a point load far from the middle, the largest moment can lie a little beside the middle.",
        ),
        sources=(
            is1905("5.3.1, 5.3.3", "Spread of loads and least bearing."),
            sp20("5.3.2, 5.3.3", "Triangle of masonry and the cases of Figure E-26."),
        ),
        related=(
            "mechanical/J-3001",
            "mechanical/J-3101",
            "mechanical/J-2402",
        ),
        formula=_formula,
    )
)
