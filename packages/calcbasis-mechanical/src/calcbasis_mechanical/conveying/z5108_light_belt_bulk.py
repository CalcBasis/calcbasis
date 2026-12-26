"""mechanical/Z-5108 — light belt for bulk goods: load, pull, power and roller spacing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LENGTH_FACTORS, LIGHT_BELT_BULK, G, interpolate, scope_error

CALC_ID = "mechanical/Z-5108"


def _formula(v, ctx):
    length = v["length"]
    line = v["volume_flow"] * v["bulk_density"] / 3600.0 / v["speed"]
    goods, belt = line * length, 2.0 * v["belt_line_mass"] * length
    factor = v["length_factor"]
    if factor is None:
        if not 25.0 <= length <= 200.0:
            raise scope_error(
                CALC_ID, "the guide gives C4 for 25 to 200 m only.", "Give length_factor for this conveyor yourself."
            )
        factor = interpolate(LENGTH_FACTORS, length)
        ctx.default_used("length_factor", factor, "1", "value of the guide for this length")
    friction = {"rolling": 0.025, "plain": 0.050}[v["bearing"]]
    pull = G * (factor * friction * (goods + belt + v["roller_mass"]) + goods * math.sin(math.radians(v["slope"])))
    out = {
        "goods_mass": goods,
        "line_load": line,
        "factor_used": factor,
        "effective_pull": pull,
        "drum_power": pull * v["speed"] / 1000.0,
    }
    if pull < 0.0:
        ctx.warn("goods_drive", "The goods drive the belt: the drive must brake.")
    if v["sag_pull"] is not None:
        out["sag_spacing"] = 8000.0 * v["sag_share"] * v["sag_pull"] / (G * (line + v["belt_line_mass"]))
        out["roller_spacing"] = out["sag_spacing"]
        if v["belt_width"] is not None:
            out["roller_spacing"] = min(out["sag_spacing"], 2.0 * v["belt_width"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Light belt for bulk goods: load, pull, power and roller spacing",
        version="1.0.0",
        summary="Mass on the belt, effective pull and power of a light belt on support rollers that carries bulk goods up or down, and the roller spacing for an allowed sag.",
        keywords=(
            "bulk goods light belt",
            "support roller spacing",
            "belt sag",
            "factor C4",
            "agricultural conveyor",
            "散料轻型带",
            "托辊间距",
            "垂度",
            "粮食输送带",
            "有效拉力",
        ),
        inputs=(
            Param(
                "volume_flow",
                "Volume of goods per hour.",
                unit="m**3/h",
                symbol="Q_V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density of the goods.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the conveyor.", unit="m", symbol="l_T", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slope",
                "Slope, positive uphill.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-30.0,
                hard_max=30.0,
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length of one strand.",
                unit="kg/m",
                symbol="m_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roller_mass",
                "Mass of all rotating rollers and drums without the drive drum.",
                unit="kg",
                symbol="m_R",
                hard_min=0.0,
            ),
            Param(
                "bearing",
                "Bearings of the support rollers.",
                kind="choice",
                choices=("rolling", "plain"),
                required=False,
                default="rolling",
                default_reason="the usual rollers",
            ),
            Param(
                "length_factor",
                "Factor C4 for scrapers and other extras; left out, the value of the guide for the length.",
                symbol="C_4",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "sag_pull",
                "Belt pull at the place where the roller spacing is wanted.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sag_share",
                "Allowed sag over the roller spacing.",
                symbol="y_r",
                required=False,
                default=0.01,
                default_reason="1 %, as in the guide",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            Param(
                "belt_width",
                "Width of the belt, to limit the spacing to twice this value.",
                unit="mm",
                symbol="b_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("goods_mass", "Mass of goods on the belt.", "kg", "m"),
            Output("line_load", "Goods per length.", "kg/m", "m_0"),
            Output("factor_used", "Factor C4 used.", "1", "C_4u"),
            Output("effective_pull", "Effective pull; negative if the goods drive the belt.", "N", "F_U"),
            Output("drum_power", "Power at the drive drum.", "kW", "P_A"),
            Output("sag_spacing", "Roller spacing at which the sag is reached.", "mm", "l_s"),
            Output("roller_spacing", "Spacing to use, not above twice the belt width.", "mm", "l_0"),
        ),
        formulas=(
            "m = Q_V·ρ·l_T/(3600·v)",
            "F_U = g·C_4·f·(m + m_B + m_R) + g·m·sin α",
            "m_B = 2·m_b·l_T, f = 0.025 or 0.050",
            "l_s = 8000·y_r·F/(g·(m_0 + m_b)), l_0 ≤ 2·b_0",
        ),
        assumptions=(
            "The feed is even and the belt runs on rollers in both strands.",
            "Between the lengths of the table C4 changes evenly.",
        ),
        limitations=(
            "For rubber belts with idler sets use the ISO 5048 method of mechanical/Z-2101.",
            "Slopes must stay below the angle at which the goods slide or roll back.",
        ),
        sources=(LIGHT_BELT_BULK,),
        related=(
            "mechanical/Z-5101",
            "mechanical/Z-2001",
            "mechanical/Z-2101",
            "mechanical/Z-5105",
        ),
        formula=_formula,
    )
)
