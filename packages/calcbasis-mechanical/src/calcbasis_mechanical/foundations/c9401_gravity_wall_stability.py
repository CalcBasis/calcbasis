"""mechanical/C-9401 — Gravity retaining wall: sliding, overturning and soil pressure (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import base_pressure, gb50007, positive

CALC_ID = "mechanical/C-9401"
SCOPE = "Follows GB 50007-2011. Highway, railway and port walls in China have their own codes."


def _formula(v, ctx):
    b, h, top = v["base_width"], v["height"], v["top_width"]
    given = [v[n] is not None for n in ("wall_weight", "weight_arm", "back_angle")]
    if (
        (top is None) == (not any(given))
        or (top is None and not all(given))
        or (top is not None and v["wall_unit_weight"] is None)
    ):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: describe the wall in one of two ways.",
            hint="Either top_width and wall_unit_weight for a wall with a vertical face, or wall_weight, weight_arm and back_angle.",
        )
    if top is None:
        weight, arm, back = v["wall_weight"], v["weight_arm"], v["back_angle"]
        if arm >= b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall's centre of gravity lies outside its base.",
                hint="weight_arm is measured from the toe.",
            )
    else:
        if top > b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the wall is wider at the top than at the base.",
                hint="For such a wall give wall_weight, weight_arm and back_angle.",
            )
        weight = v["wall_unit_weight"] * (top + b) / 2.0 * h
        arm = (b**2 + b * top + top**2) / (3.0 * (b + top))
        back = math.degrees(math.atan2(h, b - top))
    push, delta, slope = v["earth_pressure"], v["wall_friction_angle"], v["base_slope"]
    z = v["pressure_height"]
    if z is None:
        z = h / 3.0
    turned = math.radians(back - slope - delta)
    ahead, down = push * math.sin(math.radians(back - delta)), push * math.cos(math.radians(back - delta))
    tilt = math.radians(slope)
    x_f = b - z / math.tan(math.radians(back))
    z_f = z - b * math.tan(tilt)
    normal = weight * math.cos(tilt) + push * math.cos(turned)
    drive = push * math.sin(turned) - weight * math.sin(tilt)
    if normal <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the earth pressure lifts the wall.",
            hint="Check back_angle and wall_friction_angle.",
        )
    result = {"used_weight": weight, "used_weight_arm": arm, "used_back_angle": back}
    fails = []
    if drive > 0.0:
        result["sliding_safety"] = normal * v["friction"] / drive
        if result["sliding_safety"] < 1.3 * (1.0 - 1e-9):
            fails.append(f"sliding {result['sliding_safety']:.3g} (1.3)")
    if z_f > 0.0 and ahead > 0.0:
        result["overturning_safety"] = (weight * arm + down * x_f) / (ahead * z_f)
        if result["overturning_safety"] < 1.6 * (1.0 - 1e-9):
            fails.append(f"overturning {result['overturning_safety']:.3g} (1.6)")
    base = b / math.cos(tilt)
    c = (weight * arm + down * x_f - ahead * z_f) / normal
    if c <= 0.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the wall tips over.", hint="Make it wider or heavier.")
    if c >= base:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall tips backwards.",
            hint="Check the weight, its arm and the angle of the back.",
        )
    e = base / 2.0 - c
    found = base_pressure(normal, normal * e, base, 1.0, CALC_ID)
    result |= {"eccentricity": e, "mean_pressure": found["mean"], "largest_pressure": found["max"]}
    if abs(e) > 0.25 * base * (1.0 + 1e-9):
        fails.append(f"eccentricity {abs(e):.3g} m ({0.25 * base:.3g} m)")
    if v["soil_capacity"] is not None:
        use = 100.0 * max(found["mean"] / v["soil_capacity"], found["max"] / (1.2 * v["soil_capacity"]))
        result["bearing_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            fails.append(f"soil pressure at {use:.3g} % of the capacity")
    if fails:
        ctx.warn("wall_fails", "The wall does not pass (limit in brackets): " + "; ".join(fails) + ".")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Gravity retaining wall: sliding, overturning and soil pressure (GB 50007)",
        version="1.0.0",
        summary="Sliding, overturning, eccentricity and soil pressure of a gravity retaining wall under a known active earth pressure, to GB 50007-2011, 6.7.5.",
        keywords=(
            "gravity retaining wall",
            "retaining wall stability",
            "sliding safety",
            "overturning safety",
            "masonry retaining wall",
            "wall base pressure",
            "重力式挡土墙",
            "挡土墙稳定",
            "抗滑移",
            "抗倾覆",
            "基底倾斜",
            "墙背倾角",
            "毛石挡土墙",
            "GB 50007",
        ),
        inputs=(
            positive("height", "Height of the wall from the underside of its base.", "m", "h"),
            positive("base_width", "Width of the base, measured level.", "m", "b"),
            positive(
                "top_width", "Width at the top, for a wall with a vertical face and a straight back.", "m", "b_t", False
            ),
            positive("wall_unit_weight", "Unit weight of the wall, for this shape.", "kN/m**3", "γ_w", False),
            positive("wall_weight", "Weight of the wall per metre, for any other shape.", "kN/m", "G", False),
            positive(
                "weight_arm", "Level distance from the toe to the centre of gravity of the wall.", "m", "x_0", False
            ),
            Param(
                "back_angle",
                "Angle between the back of the wall and the level, below 90° when the back leans over the wall.",
                unit="deg",
                symbol="α",
                hard_min=30.0,
                hard_max=135.0,
                required=False,
            ),
            positive("earth_pressure", "Active earth pressure per metre, with the factor ψ_a (L-1301).", "kN/m", "E_a"),
            positive(
                "pressure_height",
                "Height of this force above the heel. Without it one third of the height is used, as for soil without surcharge.",
                "m",
                "z",
                False,
            ),
            Param(
                "wall_friction_angle",
                "Friction angle between soil and wall (Table 6.7.5-1).",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="no wall friction, on the safe side",
            ),
            positive("friction", "Friction factor below the base (Table 6.7.5-2).", "1", "μ"),
            Param(
                "base_slope",
                "Slope of the base, falling towards the soil. At most 5.7° on soil and 11.3° on rock.",
                unit="deg",
                symbol="α_0",
                hard_min=0.0,
                hard_max=11.4,
                default=0.0,
                default_reason="a level base",
            ),
            positive("soil_capacity", "Bearing capacity of the soil, to check the pressure.", "kPa", "f_a", False),
        ),
        outputs=(
            Output("used_weight", "Weight of the wall behind the results.", "kN/m", "G_w"),
            Output("used_weight_arm", "Its distance from the toe.", "m", "x_G"),
            Output("used_back_angle", "Angle of the back behind the results.", "deg", "α_b"),
            Output("sliding_safety", "Safety against sliding, 1.3 is needed.", "1", "K_s"),
            Output("overturning_safety", "Safety against overturning, 1.6 is needed.", "1", "K_t"),
            Output(
                "eccentricity",
                "Distance from the resultant to the centre of the base, positive towards the toe.",
                "m",
                "e",
            ),
            Output("mean_pressure", "Mean pressure below the base.", "kPa", "p_k"),
            Output("largest_pressure", "Largest pressure.", "kPa", "p_kmax"),
            Output("bearing_utilization", "Worse of p_k/f_a and p_kmax/(1.2·f_a).", "percent", "η"),
        ),
        formulas=(
            "K_s = (G_n + E_an)·μ/(E_at − G_t) ≥ 1.3",
            "G_n = G·cosα_0, G_t = G·sinα_0",
            "E_at = E_a·sin(α − α_0 − δ), E_an = E_a·cos(α − α_0 − δ)",
            "K_t = (G·x_0 + E_az·x_f)/(E_ax·z_f) ≥ 1.6",
            "E_ax = E_a·sin(α − δ), E_az = E_a·cos(α − δ)",
            "x_f = b − z/tanα, z_f = z − b·tanα_0",
            "e = b_1/2 − (G·x_0 + E_az·x_f − E_ax·z_f)/(G_n + E_an) ≤ 0.25·b_1, b_1 = b/cosα_0",
        ),
        assumptions=(
            "The check is for one metre of a long wall.",
            "The wedge that a sloping base cuts off is left out of the weight.",
            "Soil in front of the toe is not counted.",
            "Water behind the wall is drained.",
        ),
        limitations=(
            SCOPE,
            "Slip of the slope with the wall in it (C-2408) and the strength of the wall are separate checks.",
            "On soft soil check a slip below the base as well.",
            "Earthquake and water pressure must be part of earth_pressure when they act.",
        ),
        sources=(
            gb50007("5.2.1, 5.2.2, 6.7.3, 6.7.5", "Sliding, overturning, eccentricity and soil pressure of a wall."),
        ),
        related=(
            "mechanical/L-1301",
            "mechanical/C-9404",
            "mechanical/C-2101",
            "mechanical/C-2408",
        ),
        formula=_formula,
    )
)
