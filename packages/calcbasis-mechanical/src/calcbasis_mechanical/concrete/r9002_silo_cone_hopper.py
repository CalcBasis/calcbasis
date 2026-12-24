"""mechanical/R-9002 — Cone hopper of a concrete silo (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    STEEL,
    statics,
)
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9002"


def _formula(v, ctx):
    slope, phi = math.radians(v["slope"]), math.radians(v["friction_angle"])
    sin, cos = math.sin(slope), math.cos(slope)
    if v["outlet_diameter"] >= v["top_diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the outlet is as wide as the top.", hint="Both are inner diameters in m."
        )
    first, last = v["outlet_diameter"] / 2.0 / cos, v["top_diameter"] / 2.0 / cos
    low, high = v["outlet_pressure"], v["top_pressure"]
    if low is None:
        low = high
    k = math.tan(math.pi / 4.0 - phi / 2.0) ** 2
    share = cos**2 + k * sin**2
    own = v["wall_unit_weight"] * v["thickness"] / 1000.0
    goods, dead = v["goods_factor"], v["dead_factor"]
    rise = (high - low) / (last - first)

    def pressure(x):
        return low + rise * (x - first)

    def hoop(x):
        return (goods * share * pressure(x) + dead * own * cos) * x * cos / sin

    def along(x):
        store = pressure(x) * x * cos / sin / 2.0 + v["unit_weight"] * (x**2 - first**3 / x) * cos / 6.0
        return goods * store + dead * own * (x - first**2 / x) / (2.0 * sin)

    # the hoop force is a parabola over l, so its peak can lie below the top
    place = last
    if rise < 0.0:
        still = low - rise * first + dead * own * cos / (goods * share)
        place = min(max(-still / (2.0 * rise), first), last)
    fy = STEEL[v["steel"]][1]
    top_hoop, peak, pull = hoop(last), hoop(place), along(last)
    height = (last - first) * sin
    volume = math.pi / 3.0 * sin * cos**2 * (last**3 - first**3)
    return {
        "hoop_force": peak,
        "hoop_place": (place - first) * sin,
        "top_hoop_force": top_hoop,
        "meridian_force": pull,
        "hoop_bars": 1000.0 * peak / fy,
        "meridian_bars": 1000.0 * pull / fy,
        "side_pressure_factor": share,
        "wall_pressure": share * high,
        "hopper_height": height,
        "hopper_volume": volume,
        "ring_push": pull * cos,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cone hopper of a concrete silo (GB 50077)",
        version="1.0.0",
        summary="Tension along and around the wall of a cone-shaped concrete hopper from the pressure and the weight of the goods and its own weight, and the bars for it, to GB 50077.",
        keywords=(
            "cone hopper",
            "silo hopper",
            "meridional tension",
            "hoop tension",
            "shell of revolution",
            "圆锥形漏斗",
            "漏斗壁",
            "环向拉力",
            "径向拉力",
            "筒仓",
            "GB 50077",
        ),
        inputs=(
            positive("top_diameter", "Inner diameter at the top of the hopper.", "m", "d_2"),
            positive("outlet_diameter", "Inner diameter of the outlet.", "m", "d_1"),
            Param(
                "slope",
                "Slope of the hopper wall from the horizontal.",
                unit="deg",
                symbol="α",
                hard_min=20.0,
                hard_max=80.0,
            ),
            positive(
                "top_pressure",
                "Vertical pressure of the goods at the top of the hopper, characteristic value (R-9004).",
                "kPa",
                "p_v2",
            ),
            positive(
                "outlet_pressure",
                "Vertical pressure at the outlet. The same as at the top if left out, which is the rule for deep silos.",
                "kPa",
                "p_v1",
                False,
            ),
            positive("unit_weight", "Unit weight of the stored goods.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Angle of inner friction of the goods.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=60.0,
            ),
            positive("thickness", "Thickness of the hopper wall.", "mm", "t"),
            BARS,
            Param(
                "goods_factor",
                "Partial factor of the stored goods.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="GB 50077, 4.1.6",
                hard_min=1.0,
                hard_max=1.6,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "wall_unit_weight",
                "Unit weight of the wall with its lining.",
                unit="kN/m**3",
                symbol="γ_c",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("hoop_force", "Largest hoop tension, design value.", "kN/m", "N_p"),
            Output("hoop_place", "Height of this place above the outlet.", "m", "z_p"),
            Output("top_hoop_force", "Hoop tension at the top of the hopper.", "kN/m", "N_p2"),
            Output("meridian_force", "Tension along the slope at the top.", "kN/m", "N_m"),
            Output("hoop_bars", "Hoop bars per metre.", "mm**2", "A_p"),
            Output("meridian_bars", "Bars along the slope at the top, per metre.", "mm**2", "A_m"),
            Output("side_pressure_factor", "Pressure at right angles to the wall over the vertical one.", "1", "ξ"),
            Output(
                "wall_pressure", "Pressure at right angles to the wall at the top, characteristic value.", "kPa", "p_n"
            ),
            Output("hopper_height", "Height of the hopper.", "m", "h_h"),
            Output("hopper_volume", "Volume of the hopper.", "m**3", "V_h"),
            Output("ring_push", "Inward pull of the hopper on its ring beam.", "kN/m", "n_h"),
        ),
        formulas=(
            "N_p = (γ_Q·ξ·p_v + γ_G·γ_c·t·cos(α))·l·cot(α)",
            "N_m = γ_Q·[p_v·l·cot(α)/2 + γ·cos(α)·(l² − l_1³/l)/6] + γ_G·γ_c·t·(l − l_1²/l)/(2·sin(α))",
            "ξ = cos²(α) + k·sin²(α), k = tan²(45° − φ/2)",
            "p_v from p_v1 at l_1 to p_v2 at l_2 in a straight line; l = d/(2·cos(α))",
            "A_p = N_p/f_y, A_m = N_m/f_y, n_h = N_m·cos(α)",
        ),
        assumptions=(
            "Thin shell with even pressure around. The hopper hangs from its upper edge.",
            "The gate of the outlet hangs on the hopper, so the hopper carries the whole weight of the goods in it.",
        ),
        limitations=(
            SCOPE_SILO,
            "Where the hopper meets the wall or a ring beam it also bends. This is not included (H.0.2).",
            "Check the crack width of the hoop bars as in R-9001.",
            "The code takes 1.2 for the dead load (4.1.5). GB 55001-2021 asks for 1.3.",
        ),
        sources=(
            gb50077("4.2.7, 4.2.8, 5.2.1, appendices D and H", "Pressure on the hopper and its forces."),
            statics,
        ),
        related=(
            "mechanical/R-9004",
            "mechanical/R-9001",
            "mechanical/R-9304",
        ),
        formula=_formula,
    )
)
