"""mechanical/Z-5006 — capacity of a steep belt with cleats and side walls."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POCKETS, scope_error

CALC_ID = "mechanical/Z-5006"


def _formula(v, ctx):
    high, step = v["cleat_height"], v["cleat_spacing"]
    tilt = math.radians(v["slope"] - v["surcharge_angle"])
    if tilt <= 0.0:
        cover, section = step, high * step
        ctx.warn(
            "level_fill", "The material would heap above the cleats; the pocket is counted as full to their edges only."
        )
    elif high * math.cos(tilt) <= step * math.sin(tilt):
        cover = high * math.cos(tilt) / math.sin(tilt)
        section = high * cover / 2.0
    else:
        cover, section = step, step * (high - step * math.tan(tilt) / 2.0)
    pocket = section * v["useful_width"] / 1e9  # m³
    line = v["filling"] * pocket / (step / 1000.0)  # m³ per metre
    if pocket <= 1e-15:
        raise scope_error(CALC_ID, "the cleats hold nothing at this slope.", "Check slope and surcharge angle.")
    out = {
        "pocket_volume": 1000.0 * pocket,
        "pocket_share": section / (high * step),
        "covered_length": cover,
        "volume_flow": 3600.0 * line * v["speed"],
        "mass_flow": 3.6 * line * v["speed"] * v["bulk_density"],
        "load_per_length": line * v["bulk_density"],
    }
    if v["wanted_flow"] is not None:
        out["needed_speed"] = v["speed"] * v["wanted_flow"] / out["mass_flow"]
        if out["mass_flow"] < v["wanted_flow"] * (1.0 - 1e-9):
            ctx.warn("too_small", "The belt does not carry the wanted flow at this speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a steep belt with cleats and side walls",
        version="1.0.0",
        summary="Material held by each cleat of a corrugated side wall belt on a steep slope, from cleat height, spacing, slope and surcharge angle, and the flow at a given speed.",
        keywords=(
            "sidewall belt",
            "cleated belt",
            "steep conveyor",
            "corrugated sidewall",
            "pocket volume",
            "波状挡边带",
            "挡边输送带",
            "隔板",
            "大倾角输送机",
            "横隔板",
        ),
        inputs=(
            Param("slope", "Slope of the belt.", unit="deg", symbol="δ", hard_min=0.0, hard_max=90.0),
            Param(
                "surcharge_angle",
                "Angle of the free surface against the horizontal while moving.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "cleat_height",
                "Height of the cleats, square to the belt.",
                unit="mm",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cleat_spacing",
                "Distance between the cleats.",
                unit="mm",
                symbol="a_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "useful_width",
                "Free width between the side walls.",
                unit="mm",
                symbol="b_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bulk_density",
                "Bulk density of the material.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "filling",
                "Share of the pocket that is really filled.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="full pockets",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "wanted_flow",
                "Flow that the conveyor must carry.",
                unit="t/h",
                symbol="Q_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pocket_volume", "Volume in front of one cleat when full.", "L", "V_p"),
            Output("pocket_share", "This volume over the whole space between two cleats.", "1", "k_p"),
            Output("covered_length", "Length of belt covered by the material of one cleat.", "mm", "l_c"),
            Output("volume_flow", "Volume carried.", "m**3/h", "Q_V"),
            Output("mass_flow", "Mass carried.", "t/h", "Q"),
            Output("load_per_length", "Material per length.", "kg/m", "q_G"),
            Output("needed_speed", "Speed for the wanted flow.", "m/s", "v_n"),
        ),
        formulas=(
            "ε = δ − β",
            "V_p = b_u·h_c²/(2·tan ε) for h_c/tan ε ≤ a_c",
            "V_p = b_u·a_c·(h_c − a_c·tan ε/2) for a longer surface",
            "Q = 3.6·φ·V_p·ρ·v/a_c",
        ),
        assumptions=(
            "The cleats stand square to the belt and are thin.",
            "The side walls are at least as high as the cleats and are straight at their inner edge.",
        ),
        limitations=(
            "Hooked or slanted cleats hold more at steep slopes than this.",
            "Loading point and speed limit the filling. The turn at the head must let the pockets empty.",
        ),
        sources=(POCKETS,),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-6501",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
