"""mechanical/R-2107 — Extra stirrups and hanger bars where a beam carries another beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2107"


def _formula(v, ctx):
    force, fyv = v["load"] * 1000.0, stirrup_strength(v["stirrup_steel"])
    one = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0 * fyv
    side = v["depth_below"] + v["secondary_width"]
    result = {
        "needed_steel": force / fyv,
        "zone_length": 2.0 * v["depth_below"] + 3.0 * v["secondary_width"],
        "side_length": side,
        "stirrup_strength": one / 1000.0,
    }
    bar = v["hanger_diameter"]
    if bar is None:
        per_side = max(math.ceil(force / one / 2.0 * (1.0 - 1e-9)), 1)
        count, rest = 2.0 * per_side, 0.0
    else:
        count = v["stirrups"]
        if abs(count - round(count)) > 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stirrups must be a whole number.",
                hint="Count the extra stirrups on both sides together.",
            )
        per_side = count / 2.0
        rest = max(force - count * one, 0.0)
        steel = rest / (stirrup_strength(v["hanger_steel"]) * math.sin(math.radians(v["angle"])))
        bars = math.ceil(steel / (2.0 * math.pi * bar**2 / 4.0) * (1.0 - 1e-9))
        result.update({"hanger_steel_needed": steel, "hanger_bars": float(bars), "hanger_share": rest / 1000.0})
        if bars * 2.0 * math.pi * bar**2 / 4.0 > 0.0 and not 45.0 <= v["angle"] <= 60.0:
            ctx.warn("unusual_angle", "Hanger bars are bent at 45° or 60°.")
    result["extra_stirrups"] = float(count)
    result["stirrup_part"] = min(count * one, force) / 1000.0
    if per_side > 0.0:
        result["stirrup_distance"] = side / per_side
        if side / per_side < 50.0:
            ctx.warn(
                "stirrups_too_close",
                "The extra stirrups stand closer than 50 mm. Use thicker stirrups, more legs or hanger bars.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extra stirrups and hanger bars where a beam carries another beam (GB/T 50010)",
        version="1.0.0",
        summary="Extra stirrups or bent hanger bars in a main beam at the place where a secondary beam or another load hangs in its depth, and the length over which the stirrups stand, to GB/T 50010, 9.2.11.",
        keywords=(
            "hanger bars",
            "additional stirrups",
            "secondary beam",
            "main beam",
            "suspended load",
            "indirect support",
            "附加箍筋",
            "吊筋",
            "主次梁交接",
            "附加横向钢筋",
            "次梁集中力",
            "GB 50010",
        ),
        inputs=(
            positive(
                "load",
                "Design load that hangs in the beam, such as the support force of the secondary beam.",
                "kN",
                "F",
            ),
            positive("secondary_width", "Width of the secondary beam.", "mm", "b"),
            not_negative(
                "depth_below",
                "Height from the bottom bars of the main beam to the underside of the secondary beam.",
                "mm",
                "h_1",
            ),
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive("hanger_diameter", "Diameter of the hanger bars. Give it to use hanger bars.", "mm", "d_s", False),
            zero(
                "stirrups",
                "Number of extra stirrups on both sides together, when hanger bars are used.",
                "1",
                "n_v",
                "the hanger bars carry the whole load",
            ),
            Param(
                "hanger_steel",
                "Grade of the hanger bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            Param(
                "angle",
                "Angle between the bent part of the hanger bars and the axis of the beam.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="the smaller of the two usual angles, on the safe side",
                hard_min=20.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("extra_stirrups", "Extra stirrups on both sides together.", "1", "n_t"),
            Output("hanger_bars", "Number of hanger bars.", "1", "n_s"),
            Output("zone_length", "Length of the main beam in which the extra stirrups count.", "mm", "s"),
            Output("side_length", "Part of this length on each side of the secondary beam.", "mm", "s_1"),
            Output("stirrup_distance", "Largest mean distance of the extra stirrups on each side.", "mm", "s_v"),
            Output("needed_steel", "Area of upright steel for the whole load.", "mm**2", "A_sv"),
            Output("hanger_steel_needed", "Area of the hanger bars, both bent parts together.", "mm**2", "A_sb"),
            Output("stirrup_strength", "Load that one extra stirrup carries.", "kN", "F_1"),
            Output("stirrup_part", "Load on the extra stirrups.", "kN", "F_v"),
            Output("hanger_share", "Load on the hanger bars.", "kN", "F_b"),
        ),
        formulas=(
            "A_sv = F/f_yv, F_1 = n·π·d_v²/4·f_yv",
            "without hanger bars: n_t = 2·⌈F/(2·F_1)⌉",
            "with hanger bars: n_t = n_v",
            "F_v = min(n_t·F_1, F), F_b = F − F_v",
            "A_sb = F_b/(f_yv·sin(α)), n_s = A_sb/(2·π·d_s²/4), rounded up",
            "s = 2·h_1 + 3·b, s_1 = h_1 + b, s_v = s_1/(n_t/2)",
        ),
        assumptions=(
            "The extra stirrups come on top of the stirrups for shear.",
            "Each hanger bar has two bent parts, one on each side.",
        ),
        limitations=(
            SCOPE,
            "Loads on top of the main beam need no hanger steel.",
            "The hanger bars must reach the top of the beam and go on level by at least 20 diameters in tension or 10 in compression (9.2.7, 9.2.11).",
            "The bottom of a hanger bar is level over the width of the secondary beam plus 50 mm on each side.",
        ),
        sources=(gb50010("9.2.11 and 9.2.7", "Steel for loads that hang in the depth of a beam."),),
        related=(
            "mechanical/R-2102",
            "mechanical/R-2106",
        ),
        formula=_formula,
    )
)
