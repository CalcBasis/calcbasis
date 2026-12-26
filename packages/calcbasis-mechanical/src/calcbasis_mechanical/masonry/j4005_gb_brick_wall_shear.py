"""mechanical/J-4005 — seismic shear resistance of a brick wall (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    SEISMIC_FACTOR,
    SEISMIC_SCOPE,
    SEISMIC_SHEAR,
    WALL_DUTY,
    gb50003,
    gb50011,
    gb55002,
    missing,
    scope_error,
)

CALC_ID = "mechanical/J-4005"


_BARS = ((0.4, 0.10), (0.6, 0.12), (0.8, 0.14), (1.0, 0.15), (1.2, 0.12))  # Table 7.2.7


def _bar_factor(ratio: float, ctx) -> float:
    if ratio < 0.4 * (1.0 - 1e-9) or ratio > 1.2 * (1.0 + 1e-9):
        ctx.warn(
            "bar_factor",
            "The table for the bars covers walls 0.4 to 1.2 times as high as long. 0.07 is used outside it.",
        )
        return 0.07
    for (x0, y0), (x1, y1) in zip(_BARS, _BARS[1:], strict=False):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return _BARS[-1][1]


def _columns(v, area: float, ctx) -> tuple[float, float]:
    """Area of the middle tie columns and of their bars that count."""
    names = ("column_width", "column_spacing", "tensile_strength", "column_bars")
    gaps = [name for name in names if v[name] is None]
    if gaps:
        raise missing(CALC_ID, f"tie columns need {', '.join(gaps)}.", "Give the data of the columns.")
    if v["column_width"] < 240.0 or v["thickness"] < 190.0:
        raise scope_error(
            CALC_ID, "columns under 240 mm by 240 mm, or 240 by 190 in a thin wall, do not count.", "Set columns to 0."
        )
    if v["column_spacing"] > 4.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "columns more than 4 m apart do not count.", "Set columns to 0 or add columns.")
    one = v["column_width"] * v["thickness"]
    limit = (0.25 if v["outer_long_wall"] == "yes" else 0.15) * area
    concrete = min(v["columns"] * one, limit)
    if v["column_bars"] < 0.006 * one * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the columns have less than 0.6 % of bars.", "Use more bars or set columns to 0.")
    return concrete, concrete * min(v["column_bars"] / one, 0.014)


def _formula(v, ctx):
    area, ratio = v["length"] * v["thickness"], 1000.0 * v["height"] / v["length"]
    strength, factor = v["seismic_strength"], SEISMIC_FACTOR[v["duty"]]
    section = 1000.0 * v["height"] * v["thickness"]
    share, bars, bar_factor = v["bar_area"] / section, 0.0, 0.0
    if v["bar_area"] > 0.0:
        if share < 0.0007 * (1.0 - 1e-9):
            ctx.warn("few_bars", "The horizontal bars are less than 0.07 % of the section and are not counted.")
        else:
            bar_factor = _bar_factor(ratio, ctx)
            if share > 0.0017 * (1.0 + 1e-9):
                ctx.warn("many_bars", "Only bars up to 0.17 % of the section are counted.")
            bars = bar_factor * v["bar_strength"] * min(share, 0.0017) * section
    plain = strength * area
    out = {
        "masonry_resistance": plain / factor / 1000.0,
        "with_bars": (plain + bars) / factor / 1000.0,
        "seismic_factor": factor,
        "bar_ratio": share,
        "bar_factor": bar_factor,
    }
    resistance = out["with_bars"]
    if v["columns"] > 0:
        concrete, steel = _columns(v, area, ctx)
        confined = 1.1 if v["column_spacing"] <= 3.0 * (1.0 + 1e-9) else 1.0
        core = (0.5 if v["columns"] == 1 else 0.4) * v["tensile_strength"] * concrete
        core += 0.08 * v["column_bar_strength"] * steel
        total = (confined * strength * (area - concrete) + core + bars) / factor / 1000.0
        resistance = max(resistance, total)
        out |= {"with_columns": total, "column_area": concrete, "column_steel": steel}
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear is larger than the resistance of the wall.")
    return out | {"utilization": v["force"] / resistance, "resistance": resistance}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear resistance of a brick wall (GB/T 50011)",
        version="1.0.0",
        summary="Seismic shear resistance of a wall of solid or perforated brick, plain, with horizontal bars in the joints and with tie columns in the middle part.",
        keywords=(
            "brick wall",
            "shear resistance",
            "tie column",
            "joint reinforcement",
            "seismic check",
            "抗震受剪承载力",
            "构造柱",
            "水平配筋",
            "砖墙抗震验算",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "force",
                "Design shear in the wall from the earthquake combination, from mechanical/J-4003.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SEISMIC_SHEAR,
            Param("length", "Length of the wall.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height",
                "Height of the storey. For a small pier beside a window or door: clear height of the opening.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WALL_DUTY,
            Param(
                "bar_area",
                "Area of all horizontal bars in a vertical section through the storey.",
                unit="mm**2",
                symbol="A_sh",
                required=False,
                default=0.0,
                default_reason="no bars in the joints",
                hard_min=0.0,
            ),
            Param(
                "bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_yh",
                required=False,
                default=270.0,
                default_reason="bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "columns",
                "Tie columns in the middle part of the wall, without those at its ends.",
                symbol="n_c",
                required=False,
                default=0.0,
                default_reason="tie columns at the ends only",
                hard_min=0.0,
                hard_max=50.0,
                whole=True,
            ),
            Param(
                "column_width",
                "Width of a tie column along the wall. Its other side is the thickness of the wall.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_spacing",
                "Largest distance between tie columns.",
                unit="m",
                symbol="s_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Design tensile strength of the concrete of the columns: 1.10 MPa for C20, 1.27 MPa for C25.",
                unit="MPa",
                symbol="f_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_bars",
                "Area of the upright bars in one tie column.",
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
                default=270.0,
                default_reason="bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_long_wall",
                "yes: outer wall along the building, where columns may count up to 0.25 of the section instead of 0.15.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="cross wall or inner wall",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the wall.", "kN", "V_R"),
            Output("masonry_resistance", "Resistance of the masonry alone.", "kN", "V_m"),
            Output("with_bars", "Resistance with the horizontal bars.", "kN", "V_h"),
            Output("with_columns", "Resistance with the tie columns and the bars.", "kN", "V_c"),
            Output("seismic_factor", "Seismic adjustment factor.", "1", "γ_RE"),
            Output("bar_ratio", "Horizontal bars over the vertical section.", "1", "ρ_h"),
            Output("bar_factor", "Factor for the horizontal bars, Table 7.2.7.", "1", "ζ_s"),
            Output("column_area", "Area of the middle columns that counts.", "mm**2", "A_c"),
            Output("column_steel", "Area of their bars that counts.", "mm**2", "A_sc"),
        ),
        formulas=(
            "V_m = f_vE·A/γ_RE, A = L·t",
            "V_h = (f_vE·A + ζ_s·f_yh·A_sh)/γ_RE",
            "V_c = (η_c·f_vE·(A - A_c) + ζ_c·f_t·A_c + 0.08·f_yc·A_sc + ζ_s·f_yh·A_sh)/γ_RE",
            "ζ_c = 0.5 for one column, 0.4 for more; η_c = 1.1 for s_c ≤ 3 m, else 1.0",
            "V_R = max(V_h, V_c), U = V/V_R",
        ),
        assumptions=(
            "Perforated bricks count with the gross section.",
            "The columns stand evenly in the middle part of the wall.",
            "Where the area of the columns is limited, their bars are reduced in the same proportion.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "Outside the ratios of Table 7.2.7 the bars count with 0.07, the lowest value that the commentary names.",
            "Check compression as well: resistance without an earthquake over the seismic factor.",
            "The code uses the columns only when the wall fails without them; the larger of the two values is given here.",
        ),
        sources=(
            gb50011("7.2.7", "Equations 7.2.7-1 to 7.2.7-3 and Table 7.2.7."),
            gb55002("4.3.1", "Seismic adjustment factors of masonry walls, Table 4.3.1."),
            gb50003("10.2.2", "The same equations in the masonry code."),
        ),
        related=(
            "mechanical/J-4003",
            "mechanical/J-4004",
            "mechanical/J-4006",
            "mechanical/J-2203",
        ),
        formula=_formula,
    )
)
