"""mechanical/Z-5309 — tapered rollers for a conveyor bend."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import TAPER, one_of, scope_error

CALC_ID = "mechanical/Z-5309"


def _formula(v, ctx):
    small, length = v["small_diameter"], v["roller_length"]
    if one_of(CALC_ID, v, ("inner_radius", "taper")) == "taper":
        radius = small / 2.0 / math.sin(math.radians(v["taper"]) / 2.0)
    else:
        radius = v["inner_radius"]
        if small >= radius:
            raise scope_error(CALC_ID, "the bend is as tight as the roller is thick.", "Check radius and diameter.")
    growth = (radius + length) / radius
    out = {
        "cone_angle": 2.0 * math.degrees(math.asin(small / 2.0 / radius)),
        "bend_radius": radius,
        "large_diameter": small * growth,
        "speed_ratio": growth,
    }
    if v["inner_pitch"] is not None:
        if v["inner_pitch"] <= small:
            raise CalcError("invalid_value", f"{CALC_ID}: the rollers would touch.", hint="Increase the inner pitch.")
        turn = math.radians(v["bend_angle"])
        count = float(math.ceil(turn * radius / v["inner_pitch"] * (1.0 - 1e-9)))
        out["rollers"], out["outer_pitch"] = count, turn * (radius + length) / count
    if v["speed"] is not None:
        turning = 1000.0 * v["speed"] / (radius + length / 2.0)
        out["roller_speed"] = turning * radius / (small / 2.0) * 30.0 / math.pi
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tapered rollers for a conveyor bend",
        version="1.0.0",
        summary="Taper, large diameter and speed of the conical rollers of a bend so that a load turns without slip, or the bend radius that fits a given taper, with the number of rollers.",
        keywords=(
            "tapered roller conveyor curve",
            "conical roller",
            "roller conveyor bend",
            "taper angle",
            "bend radius",
            "锥辊",
            "锥形辊子",
            "辊道弯道",
            "锥度",
            "转弯半径",
        ),
        inputs=(
            Param(
                "small_diameter",
                "Diameter at the inner end of the roller.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roller_length",
                "Length of the conical part.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_radius",
                "Radius of the bend at the inner end of the rollers. Give this or the taper.",
                unit="mm",
                symbol="r_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "taper",
                "Full cone angle of the roller.",
                unit="deg",
                symbol="τ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "bend_angle",
                "Angle of the bend.",
                unit="deg",
                symbol="α",
                required=False,
                default=90.0,
                default_reason="quarter turn",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "inner_pitch",
                "Pitch of the rollers at the inner end, for their number.",
                unit="mm",
                symbol="p_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the load in the middle of the roller.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cone_angle", "Full cone angle of the roller.", "deg", "τ_r"),
            Output("bend_radius", "Radius at the inner end of the rollers.", "mm", "r_b"),
            Output("large_diameter", "Diameter at the outer end.", "mm", "d_o"),
            Output("rollers", "Number of rollers in the bend.", "1", "z"),
            Output("outer_pitch", "Pitch at the outer end.", "mm", "p_o"),
            Output("roller_speed", "Speed of the rollers.", "rpm", "n"),
            Output("speed_ratio", "Speed at the outer end over that at the inner end.", "1", "i"),
        ),
        formulas=(
            "τ_r = 2·asin(d_i/(2·r_b))",
            "d_o = d_i·(r_b + b)/r_b, i = (r_b + b)/r_b",
            "n = v/(r_b + b/2)·r_b/(d_i/2)·30/π",
            "z = ⌈α·r_b/p_i⌉, p_o = α·(r_b + b)/z",
        ),
        assumptions=(
            "The upper line of every roller is level and points to the centre of the bend.",
            "The radius is measured along this upper line.",
        ),
        limitations=(
            "With parallel rollers the load slips: its outer side needs more speed by the ratio given here.",
            "Three rollers must stay under the load also on its outer side: compare the outer pitch with mechanical/Z-5301.",
        ),
        sources=(TAPER,),
        related=(
            "mechanical/Z-5310",
            "mechanical/Z-5301",
            "mechanical/Z-5311",
        ),
        formula=_formula,
    )
)
