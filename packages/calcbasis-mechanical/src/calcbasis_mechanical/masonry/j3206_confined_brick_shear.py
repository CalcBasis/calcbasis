"""mechanical/J-3206 — shear of a confined brick wall with horizontal bars and tie columns (JGJ 13)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CORE_CONCRETE, CORE_GRADE, jgj13, missing, on_line, scope_error

CALC_ID = "mechanical/J-3206"


_BARS = ((0.4, 0.10), (0.6, 0.12), (0.8, 0.14), (1.0, 0.15), (1.2, 0.12))  # Table 4.2.2


def _columns(v, area: float, ctx) -> tuple[float, float]:
    """Area of the middle tie columns and of their bars that count."""
    gaps = [name for name in ("column_width", "column_spacing", "column_bars") if v[name] is None]
    if gaps:
        raise missing(CALC_ID, f"tie columns need {', '.join(gaps)}.", "Give the data of the columns.")
    if v["column_width"] < 240.0 * (1.0 - 1e-9) or v["thickness"] < 190.0 * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "columns under 240 mm by the wall of 190 or 240 mm do not count.", "Set columns to 0."
        )
    if v["column_spacing"] > 4.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "columns more than 4 m apart do not count.", "Set columns to 0 or add columns.")
    one = v["column_width"] * v["thickness"]
    if v["column_bars"] < 0.006 * one * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the columns have less than 0.6 % of bars.", "Use more bars or set columns to 0.")
    limit = (0.25 if v["outer_long_wall"] == "yes" else 0.15) * area
    if v["columns"] * one > limit * (1.0 + 1e-9):
        ctx.warn("much_concrete", "The columns take a larger part of the wall than the standard lets count.")
    concrete = min(v["columns"] * one, limit)
    return concrete, v["columns"] * one * min(v["column_bars"] / one, 0.014)


def _formula(v, ctx):
    area, section = 1000.0 * v["length"] * v["thickness"], 1000.0 * v["height"] * v["thickness"]
    ratio, share = v["height"] / v["length"], v["bar_area"] / section
    factor = bars = 0.0
    if v["bar_area"] > 0.0:
        if not 0.4 * (1.0 - 1e-9) <= ratio <= 1.2 * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID,
                f"the table for the bars covers walls 0.4 to 1.2 times as high as long, not {ratio:.3g}.",
                "Set bar_area to 0 to leave the bars out.",
            )
        if share < 0.0007 * (1.0 - 1e-9):
            ctx.warn("few_bars", "The horizontal bars are less than 0.07 % of the section and are not counted.")
        else:
            factor = on_line(_BARS, ratio)
            if share > 0.0017 * (1.0 + 1e-9):
                ctx.warn("many_bars", "Only bars up to 0.17 % of the section are counted.")
            bars = factor * v["bar_strength"] * min(share, 0.0017) * section
    masonry, core, concrete = v["shear_strength"] * area, 0.0, 0.0
    if v["columns"] > 0:
        concrete, steel = _columns(v, area, ctx)
        confined = 1.1 if v["column_spacing"] <= 3.0 * (1.0 + 1e-9) else 1.0
        masonry = confined * v["shear_strength"] * (area - concrete)
        core = (0.5 if v["columns"] == 1 else 0.4) * CORE_CONCRETE[v["concrete"]] * concrete
        core += 0.08 * v["column_bar_strength"] * steel
    capacity = (masonry + core + bars) / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above what the wall carries.")
    return {
        "capacity": capacity,
        "utilization": v["force"] / capacity,
        "masonry_part": masonry / 1000.0,
        "bar_part": bars / 1000.0,
        "column_part": core / 1000.0,
        "bar_factor": factor,
        "bar_ratio": share,
        "column_area": concrete,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a confined brick wall with horizontal bars and tie columns (JGJ 13)",
        version="1.0.0",
        summary="Shear force that a brick wall carries under wind or other static load with bars in its joints and tie columns in the middle.",
        keywords=(
            "confined masonry",
            "brick wall",
            "shear",
            "tie column",
            "horizontal bars",
            "约束砌体",
            "约束砖砌体",
            "受剪承载力",
            "构造柱",
            "水平配筋",
            "JGJ 13",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force", "Design shear force in the wall.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry (mechanical/J-1003).",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the wall with its columns.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height",
                "Height of the storey, or of the opening beside a small pier.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_area",
                "Area of all horizontal bars in the vertical section of the storey.",
                unit="mm**2",
                symbol="A_sh",
                required=False,
                default=0.0,
                default_reason="no bars in the joints",
                hard_min=0.0,
            ),
            Param(
                "bar_strength",
                "Design strength of the horizontal bars.",
                unit="MPa",
                symbol="f_yh",
                required=False,
                default=270.0,
                default_reason="HPB300 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "columns",
                "Number of tie columns in the middle part, without those at the ends.",
                symbol="n",
                required=False,
                default=0,
                default_reason="none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "column_width",
                "Length of one column along the wall.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_spacing",
                "Distance between the columns.",
                unit="m",
                symbol="s_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CORE_GRADE,
            Param(
                "column_bars",
                "Area of the vertical bars in one column.",
                unit="mm**2",
                symbol="A_s1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_yc",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_long_wall",
                "yes: outer wall along the building, where columns count up to 0.25 of the section instead of 0.15.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="cross wall or inner wall",
            ),
        ),
        outputs=(
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("masonry_part", "Part of the brickwork.", "kN", "V_m"),
            Output("bar_part", "Part of the horizontal bars.", "kN", "V_s"),
            Output("column_part", "Part of the tie columns.", "kN", "V_c"),
            Output("bar_factor", "Factor for the horizontal bars.", "1", "ζ_s"),
            Output("bar_ratio", "Horizontal bars over the vertical section.", "1", "ρ_h"),
            Output("column_area", "Area of the columns that counts.", "mm**2", "A_c"),
        ),
        formulas=(
            "V ≤ V_u = f_v·A + ζ_s·f_yh·A_sh, without columns",
            "V ≤ V_u = η_c·f_v·(A - A_c) + ζ_c·f_t·A_c + 0.08·f_yc·A_sc + ζ_s·f_yh·A_sh",
            "ζ_c = 0.5 (one column), 0.4 (more); η_c = 1.1 for s_c ≤ 3 m, else 1.0",
            "ζ_s = 0.10, 0.12, 0.14, 0.15, 0.12 for H/l = 0.4, 0.6, 0.8, 1.0, 1.2",
            "A_c ≤ 0.15·A, outer long walls 0.25·A; 0.0007 ≤ ρ_h ≤ 0.0017",
        ),
        assumptions=(
            "The columns stand evenly in the middle part of the wall, and tie beams join them at every floor.",
            "Between the printed ratios of height to length the factor for the bars follows a straight line.",
        ),
        limitations=(
            "Follows JGJ 13-2014 for static loads. For earthquakes use mechanical/J-4005.",
            "The standard adds no help from the vertical load.",
            "The bars of the columns count up to 1.4 % of their section.",
        ),
        sources=(jgj13("4.2.2, 4.2.3", "Equations 4.2.2 and 4.2.3, and Table 4.2.2."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3204",
            "mechanical/J-3207",
            "mechanical/J-4005",
        ),
        formula=_formula,
    )
)
