"""mechanical/J-2503 — free-standing masonry wall in the wind (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_MORTAR, IS_SCOPE, between, is1905, is_tension, nbc_masonry, scope_error, sp20

CALC_ID = "mechanical/J-2503"


_RATIO = ((0.285, 10.0), (0.575, 7.0), (0.860, 5.0), (1.150, 4.0))  # Table 11


def _table_ratio(pressure):
    if pressure > 1.15 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "Table 11 ends at a wind pressure of 1.15 kN/m².", "Design the wall by other means.")
    for (low, first), (high, second) in zip(_RATIO, _RATIO[1:], strict=False):
        if pressure <= high:
            return between(first, second, max(pressure - low, 0.0) / (high - low))
    return _RATIO[-1][1]


def _formula(v, ctx):
    pressure, height, weight = v["wind_pressure"], v["height"], v["unit_weight"]
    thickness, upper = v["thickness"] / 1000.0, v["damp_course_height"]
    if upper is not None and upper > height:
        raise scope_error(CALC_ID, "the damp-proof course lies below the foot of the wall.", "Check the two heights.")
    ratio = _table_ratio(pressure)
    least = 1000.0 * max(height / ratio, (upper or 0.0) / (0.75 * ratio))
    tension = (3.0 * pressure * (height / thickness) ** 2 - weight * height) / 1000.0
    allowed = is_tension(v["mortar"], v["boundary_wall"] == "yes")
    foot = weight * thickness**2 / (pressure * height)
    course = foot if upper is None else weight * thickness**2 / (pressure * upper)
    use = 1.5 / foot
    if allowed > 0.0:
        use = min(use, max(tension, 0.0) / allowed)
    if upper is not None:
        use = max(use, 1.5 / course)
    if use > 1.0 + 1e-9:
        ctx.warn("unsafe", "The wall fails the check: too much tension, and too little weight against overturning.")
    if v["thickness"] + v["plaster"] < least * (1.0 - 1e-9):
        ctx.warn("thinner_than_table", "The wall is thinner than the table of the code asks for.")
    if allowed < 0.07 and v["mortar"] not in ("H1", "H2", "M1"):
        ctx.warn("table_needs_better_mortar", "The table holds only for mortar M1 or better.")
    return {
        "utilization": use,
        "table_thickness": least,
        "table_ratio": ratio,
        "tension": tension,
        "permissible_tension": allowed,
        "safety_foot": foot,
        "safety_damp_course": course,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Free-standing masonry wall in the wind (IS 1905)",
        version="1.0.0",
        summary="Compound wall or parapet under wind: thickness from the height-to-thickness table, tension at the foot, and safety against overturning.",
        keywords=(
            "free-standing wall",
            "compound wall",
            "boundary wall",
            "parapet",
            "wind",
            "height to thickness ratio",
            "overturning",
            "独立墙",
            "围墙",
            "女儿墙",
            "抗风",
            "高厚比",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
        ),
        inputs=(
            Param(
                "wind_pressure",
                "Design wind pressure on the wall.",
                unit="kN/m**2",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height from 150 mm below the ground, or from the top of the footing if that is higher, to the top.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the masonry without plaster.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plaster",
                "Thickness of the plaster on both sides together. Only the table counts it.",
                unit="mm",
                symbol="t_pl",
                required=False,
                default=0.0,
                default_reason="no plaster",
                hard_min=0.0,
            ),
            Param(
                "unit_weight",
                "Weight of the masonry; about 20 kN/m³ for brickwork.",
                unit="kN/m**3",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            IS_MORTAR,
            Param(
                "boundary_wall",
                "yes: use the higher tension that the designer may allow for boundary walls.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the ordinary values",
            ),
            Param(
                "damp_course_height",
                "Height of the wall above a horizontal damp-proof course that cannot take tension.",
                unit="m",
                symbol="H_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Result of the check by tension or overturning. The wall is safe up to 1.", "1", "U"),
            Output("table_thickness", "Least thickness by the table, plaster included.", "mm", "t_min"),
            Output("table_ratio", "Height-to-thickness ratio of the table.", "1", "r"),
            Output("tension", "Tension at the foot; negative if the foot stays in compression.", "MPa", "f_t"),
            Output("permissible_tension", "Permissible tension across the bed joints.", "MPa", "f_ta"),
            Output("safety_foot", "Moment from the weight over the moment from the wind, at the foot.", "1", "F_1"),
            Output(
                "safety_damp_course",
                "The same at the damp-proof course; equal to the foot if there is none.",
                "1",
                "F_2",
            ),
        ),
        formulas=(
            "f_t = 3·p·H²/t² - w·H",
            "F_1 = w·t²/(p·H), F_2 = w·t²/(p·H_d)",
            "U = max(min(f_t/f_ta, 1.5/F_1), 1.5/F_2 with a damp-proof course)",
            "t_min = max(H/r, H_d/(0.75·r))",
            "r = 10, 7, 5, 4 at p = 0.285, 0.575, 0.86, 1.15 kN/m²",
        ),
        assumptions=(
            "The wall stands alone: no piers, cross walls or returns help it.",
            "The wind acts evenly over the whole height, and the foot is held by the ground or footing.",
            "A wall passes if the tension at the foot is allowed, or if its weight alone gives a safety of 1.5 against overturning.",
        ),
        limitations=(
            IS_SCOPE,
            "The table may be used without a design in seismic zones I and II only; elsewhere check the wall for earthquake too.",
            "The compressive stress at the foot is not checked; it is small for low walls.",
            "The footing and the soil are not checked.",
        ),
        sources=(
            is1905("5.5.2.1, Table 11, 5.4.2, 4.2.2.7", "Table, damp-proof course, tension and overturning."),
            nbc_masonry("5.5.2.1, Table 11, 5.4.2, 4.2.2.7", "Second print of the same clauses."),
            sp20("Example 13", "Tension at the foot of a free-standing wall."),
        ),
        related=(
            "mechanical/J-1109",
            "mechanical/J-2501",
            "mechanical/J-2402",
            "mechanical/J-1309",
        ),
        formula=_formula,
    )
)
