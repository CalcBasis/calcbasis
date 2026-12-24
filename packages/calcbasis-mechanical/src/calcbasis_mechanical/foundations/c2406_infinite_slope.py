"""mechanical/C-2406 — Safety of a long slope with a shallow slip (infinite slope)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import WATER
from ._gb import SCOPE_FREE, not_negative, positive, statics

CALC_ID = "mechanical/C-2406"
SCOPE = SCOPE_FREE


def _formula(v, ctx):
    beta, phi, c = math.radians(v["slope_angle"]), math.radians(v["friction_angle"]), v["cohesion"]
    if c == 0.0 and phi == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a soil with neither cohesion nor friction has no slope.",
            hint="Give one of them.",
        )
    depth, wet = v["slip_depth"], v["water_height"]
    if wet > depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water stands above the ground.",
            hint="water_height is measured upward from the slip plane, at most slip_depth.",
        )
    full = v["saturated_weight"]
    if wet > 0.0 and full is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: with water in the slope, saturated_weight is needed.",
            hint="Unit weight of the soil with its voids full of water.",
        )
    if full is not None and full <= WATER:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: saturated soil must weigh more than water.",
            hint="Usual values are 18 to 22 kN/m³.",
        )
    weight = v["unit_weight"] * (depth - wet) + (full * wet if wet else 0.0)
    cosine, sine, slope = math.cos(beta), math.sin(beta), math.tan(phi)
    normal, water = weight * cosine**2, WATER * wet * cosine**2
    driving = weight * sine * cosine
    strength = c + (normal - water) * slope
    safety = strength / driving
    result = {
        "safety": safety,
        "shear_stress": driving,
        "shear_strength": strength,
        "normal_stress": normal,
        "pore_pressure": water,
        "friction_safety": (normal - water) * slope / driving,
    }
    lack = (v["required_safety"] * driving - (normal - water) * slope) / depth
    if lack > 0.0 and c > 0.0:
        result["allowed_depth"] = c / lack
    if safety < v["required_safety"] * (1.0 - 1e-9):
        ctx.warn("slope_not_safe", "The safety factor is below the value that is wanted.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Safety of a long slope with a shallow slip (infinite slope)",
        version="1.0.0",
        summary="Safety factor of a long, even slope against a slip parallel to its surface, dry or with water seeping down the slope, and the depth at which it fails.",
        keywords=(
            "hillside slide after heavy rain",
            "下大雨后山坡会不会滑",
            "山坡表层滑动",
            "infinite slope",
            "slope stability",
            "shallow slide",
            "seepage parallel to slope",
            "factor of safety slope",
            "critical depth",
            "无限边坡",
            "边坡稳定",
            "浅层滑动",
            "渗流作用边坡",
            "安全系数",
            "平面滑动",
        ),
        inputs=(
            Param(
                "slope_angle",
                "Angle of the slope to the horizontal.",
                unit="deg",
                symbol="β",
                hard_min=1.0,
                hard_max=80.0,
            ),
            positive("slip_depth", "Depth of the slip plane below the surface, measured vertically.", "m", "z"),
            not_negative("cohesion", "Effective cohesion on the slip plane.", "kPa", "c'"),
            Param(
                "friction_angle",
                "Effective friction angle on the slip plane.",
                unit="deg",
                symbol="φ'",
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive("unit_weight", "Unit weight of the soil above the water.", "kN/m**3", "γ"),
            not_negative(
                "water_height",
                "Height of the water table above the slip plane, measured vertically; 0 for a dry slope, slip_depth for seepage up to the surface.",
                "m",
                "h_w",
            ),
            positive(
                "saturated_weight",
                "Unit weight of the saturated soil below the water table.",
                "kN/m**3",
                "γ_sat",
                False,
            ),
            positive(
                "required_safety",
                "Safety factor that is wanted.",
                "1",
                "F_r",
                default=1.5,
                default_reason="the usual value for lasting slopes",
            ),
        ),
        outputs=(
            Output("safety", "Safety factor of the slope.", "1", "F_S"),
            Output(
                "allowed_depth",
                "Depth of a slip plane at which the wanted safety is just met, with the water in the same proportion. Missing when friction alone is enough or there is no cohesion.",
                "m",
                "z_a",
            ),
            Output("shear_stress", "Shear stress on the slip plane.", "kPa", "τ"),
            Output("shear_strength", "Shear strength on the slip plane.", "kPa", "τ_f"),
            Output("normal_stress", "Total normal stress on the slip plane.", "kPa", "σ_n"),
            Output("pore_pressure", "Water pressure on the slip plane.", "kPa", "u"),
            Output("friction_safety", "Part of the safety factor from friction.", "1", "F_φ"),
        ),
        formulas=(
            "F_S = τ_f/τ, τ_f = c' + (σ_n − u)·tan φ', F_φ = (σ_n − u)·tan φ'/τ",
            "w = γ·(z − h_w) + γ_sat·h_w",
            "σ_n = w·cos²β, τ = w·sin β·cos β, u = γ_w·h_w·cos²β",
            "z_a = z·c'/(F_r·τ − (σ_n − u)·tan φ')",
        ),
        assumptions=(
            "The slope is long compared with the depth of the slip, so the forces on the two sides of a slice cancel.",
            "The water flows parallel to the slope.",
            "A dry slope of sand has F_S = tan φ'/tan β at any depth.",
        ),
        limitations=(
            SCOPE,
            "Deep, curved slips and slips through a weak layer need another method.",
            "Suction above the water table and roots are not counted.",
            "A building near the crest adds load, see mechanical/C-2405 and C-2303.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-2405",
            "mechanical/C-2303",
            "mechanical/C-2401",
        ),
        formula=_formula,
    )
)
