"""mechanical/C-9406 — Masonry retaining wall or breast wall on a hillside (IS 14458 Part 2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is14458_2, positive, statics, zero

CALC_ID = "mechanical/C-9406"
SCOPE = "Follows IS 14458 (Part 2):1997, 5 and 6, with Coulomb's earth pressure."
WATER = 9.81


def _formula(v, ctx):
    height, base, top = v["height"], v["base_width"], v["top_width"]
    dip, lean = v["base_dip"], v["back_batter"]
    full = height + base * dip
    back_top = base - lean * full
    front_top = back_top - top
    if front_top < -1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: base, top and batter do not fit. The front would hang over the toe.",
            hint="Use a wider base, a thinner top or less batter.",
        )
    corners = [(0.0, 0.0), (base, -base * dip), (back_top, height), (front_top, height)]
    area = first = level = 0.0
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1], strict=True):
        cross = x1 * y2 - x2 * y1
        area += cross / 2.0
        first += (x1 + x2) * cross / 6.0
        level += (y1 + y2) * cross / 6.0
    weight, arm, rise = v["wall_unit_weight"] * area, first / area, level / area
    phi, delta, slope = (math.radians(v[n]) for n in ("friction_angle", "wall_friction_angle", "backfill_slope"))
    theta, quake = math.atan(lean), math.atan(v["seismic_coefficient"])
    if delta > phi:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: wall_friction_angle must not be larger than friction_angle.",
            hint="Often 2/3 of the friction angle.",
        )
    if phi - slope - quake < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the backfill slope is too steep for its friction angle.",
            hint="No active wedge exists with this slope and earthquake.",
        )

    def active(shake):
        root = math.sqrt(
            math.sin(phi + delta)
            * math.sin(phi - slope - shake)
            / (math.cos(delta + theta + shake) * math.cos(slope - theta))
        )
        return math.cos(phi - theta - shake) ** 2 / (
            math.cos(shake) * math.cos(theta) ** 2 * math.cos(delta + theta + shake) * (1.0 + root) ** 2
        )

    still, shaken = active(0.0), active(quake)
    soil = v["soil_unit_weight"]
    extra = v["surcharge"] * full * math.cos(theta) * math.cos(slope) / math.cos(slope - theta)
    pushes = [
        (still * soil * full**2 / 2.0, full / 3.0),
        (still * extra, full / 2.0),
        ((shaken - still) * (soil * full**2 / 2.0 + extra), full / 2.0),
    ]
    heel = -base * dip
    across = sum(p for p, _ in pushes) * math.cos(delta + theta)
    down = sum(p for p, _ in pushes) * math.sin(delta + theta)
    tilt = sum(p * math.cos(delta + theta) * (heel + h) for p, h in pushes)
    hold = sum(p * math.sin(delta + theta) * (base - lean * h) for p, h in pushes)
    deep = v["water_height"] if v["water_height"] is not None else full
    if deep > full * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: water_height is larger than the height of the back.",
            hint="It counts from the heel.",
        )
    if v["water_share"] < 30.0 * (1.0 - 1e-12):
        ctx.warn("water_share_low", "IS 14458 asks for at least 30 % of the water pressure even with good drains.")
    water = v["water_share"] / 100.0 * WATER * deep
    push = water * deep / 2.0
    across += push
    down += push * lean
    tilt += push * (heel + deep / 3.0)
    hold += push * lean * (base - lean * deep / 3.0)
    # The uplift acts square to the base: zero at the toe, full at the heel.
    plane = math.atan(dip)
    sole = base / math.cos(plane)
    lift = water * sole / 2.0
    inertia = v["seismic_coefficient"] * weight
    across += inertia
    hold += weight * arm
    upset = tilt + inertia * rise + lift * 2.0 / 3.0 * sole
    upright = weight + down
    press = upright * math.cos(plane) + across * math.sin(plane) - lift
    slip = across * math.cos(plane) - upright * math.sin(plane)
    if press <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the uplift is larger than the weight.",
            hint="Drain the wall or use a heavier one.",
        )
    static = v["seismic_coefficient"] == 0.0
    result = {
        "active_coefficient": shaken,
        "earth_force": sum(p for p, _ in pushes),
        "water_force": push,
        "horizontal_force": across,
        "wall_weight": weight,
        "uplift": lift,
    }
    asked = (2.0, 1.5) if static else (1.5, 1.0)
    if upset > 0.0:
        turn = hold / upset
        result["overturning_safety"] = turn
        if turn < asked[0] * (1.0 - 1e-9):
            ctx.warn("overturning", f"The safety against overturning is {turn:.3g}. IS 14458 asks for {asked[0]:.3g}.")
    grip = press * math.tan(math.radians(v["base_friction_angle"])) + v["base_adhesion"] * sole
    if slip > 0.0:
        result["sliding_safety"] = grip / slip
        if grip / slip < asked[1] * (1.0 - 1e-9):
            ctx.warn("sliding", f"The safety against sliding is {grip / slip:.3g}. IS 14458 asks for {asked[1]:.3g}.")
    else:
        ctx.warn(
            "no_sliding_force",
            "The dip of the base takes the whole horizontal force, so there is no force along the base.",
        )
    place = (hold - upset) / press
    if place <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the resultant lies in front of the toe. The wall falls over.",
            hint="Use a wider base.",
        )
    off = sole / 2.0 - place
    if place >= sole:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the resultant lies behind the heel. The wall leans on the hill.",
            hint="Use less batter. Such a wall is a lining and needs another check.",
        )
    if abs(off) <= sole / 6.0 * (1.0 + 1e-9):
        toe = max(press / sole * (1.0 + 6.0 * off / sole), 0.0)
        back = max(press / sole * (1.0 - 6.0 * off / sole), 0.0)
    elif off > 0.0:
        toe, back = 2.0 * press / (3.0 * place), 0.0
        ctx.warn("base_opens", "The base opens at the heel. IS 14458 asks for pressure along the whole base.")
    else:
        toe, back = 0.0, 2.0 * press / (3.0 * (sole - place))
        ctx.warn("base_opens", "The base opens at the toe, because the wall leans on the hill.")
    result |= {"toe_pressure": toe, "heel_pressure": back}
    if lift > 0.0:
        result["flotation_safety"] = upright * math.cos(plane) / lift
        if result["flotation_safety"] < 1.25 * (1.0 - 1e-9):
            ctx.warn("flotation", "The safety against uplift is below 1.25.")
    if v["allowed_pressure"] is not None:
        use = 100.0 * max(toe, back) / (v["allowed_pressure"] * (1.0 if static else 1.33))
        result["soil_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("soil_overloaded", f"The soil pressure is {use:.4g} % of the allowed value.")
    if dip > (1.0 + 1e-9) / 3.0:
        ctx.warn("dip_steep", "IS 14458 goes up to a dip of 1 down on 3 along.")
    if lean < -(1.0 + 1e-9) / 3.0:
        ctx.warn("batter_steep", "IS 14458 goes up to a batter of 1 along on 3 up.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Masonry retaining wall or breast wall on a hillside (IS 14458 Part 2)",
        version="1.0.0",
        summary="Overturning, sliding, soil pressure and uplift of a gravity wall in a hill area, with a base that dips to the hill, a back that leans to the hill and at least 30 % water pressure.",
        keywords=(
            "山路边的石头挡墙",
            "石头挡墙 挡山坡",
            "stone wall above a mountain road",
            "retaining wall",
            "breast wall",
            "hill road",
            "hillside",
            "gravity wall",
            "masonry wall",
            "dry stone wall",
            "dip of base",
            "batter",
            "overturning",
            "sliding",
            "挡土墙",
            "护墙",
            "仰斜式挡墙",
            "山区挡墙",
            "重力式挡墙",
            "浆砌石挡墙",
            "基底逆坡",
            "IS 14458",
        ),
        inputs=(
            positive("height", "Height of the wall above the toe.", "m", "H"),
            positive("base_width", "Horizontal width of the base.", "m", "B"),
            positive("top_width", "Width of the top.", "m", "b_t"),
            Param(
                "base_dip",
                "Drop of the base to the hill per metre of width. IS 14458 goes up to 1/3.",
                unit="1",
                symbol="n_b",
                hard_min=0.0,
                default=0.0,
                default_reason="level base, on the safe side for sliding",
            ),
            Param(
                "back_batter",
                "Batter of the back, along over up. Positive when the back slopes away from the hill at the top, negative when the wall leans to the hill (breast wall, up to -1/3).",
                unit="1",
                symbol="m_b",
                default=0.0,
                default_reason="vertical back",
            ),
            positive("wall_unit_weight", "Unit weight of the wall.", "kN/m**3", "γ_w1"),
            positive("soil_unit_weight", "Unit weight of the backfill.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Friction angle of the backfill.",
                unit="deg",
                symbol="φ",
                hard_min=10.0,
                hard_max=45.0,
            ),
            Param(
                "wall_friction_angle",
                "Friction angle between backfill and wall.",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="no wall friction, on the safe side",
            ),
            Param(
                "backfill_slope",
                "Slope of the backfill.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=44.0,
                default=0.0,
                default_reason="level backfill",
            ),
            Param(
                "base_friction_angle",
                "Friction angle below the base.",
                unit="deg",
                symbol="δ_b",
                hard_min=5.0,
                hard_max=50.0,
            ),
            zero("base_adhesion", "Adhesion below the base.", "kPa", "c_b", "left out, on the safe side"),
            Param(
                "surcharge",
                "Load on the backfill. IS 14458 takes 250 to 500 kg/m².",
                unit="kPa",
                symbol="q",
                hard_min=0.0,
                default=5.0,
                default_reason="about 500 kg/m², the upper value of the code",
            ),
            positive(
                "water_share",
                "Share of the full water pressure that acts on back and base.",
                "percent",
                "r_w",
                default=100.0,
                default_reason="full water pressure, on the safe side. The code allows 30 % with good drains",
            ),
            positive(
                "water_height", "Height of the water above the heel. Left out, the full height.", "m", "h_w", False
            ),
            Param(
                "seismic_coefficient",
                "Horizontal earthquake coefficient.",
                unit="1",
                symbol="k_h",
                hard_min=0.0,
                hard_max=0.4,
                default=0.0,
                default_reason="static check",
            ),
            positive("allowed_pressure", "Allowed soil pressure.", "kPa", "q_a", False),
        ),
        outputs=(
            Output(
                "active_coefficient",
                "Coefficient of the active pressure, with the earthquake when there is one.",
                "1",
                "K_a",
            ),
            Output("earth_force", "Earth pressure on the back, with surcharge and earthquake.", "kN/m", "P_a"),
            Output("water_force", "Horizontal water pressure on the back.", "kN/m", "P_w"),
            Output("horizontal_force", "Horizontal force on the wall.", "kN/m", "H_t"),
            Output("wall_weight", "Weight of the wall.", "kN/m", "W"),
            Output("uplift", "Uplift of the water, square to the base.", "kN/m", "U"),
            Output("overturning_safety", "Safety against overturning about the toe.", "1", "F_o"),
            Output("sliding_safety", "Safety against sliding along the base.", "1", "F_s"),
            Output("flotation_safety", "Weight and downward force over the uplift.", "1", "F_f"),
            Output("toe_pressure", "Pressure at the toe.", "kPa", "p_t"),
            Output("heel_pressure", "Pressure at the heel.", "kPa", "p_h"),
            Output("soil_utilization", "Largest pressure over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "P_a = K_a·(γ·h²/2 + q·h·cos θ·cos β/cos(β − θ))",
            "P_w = r_w·γ_w·h_w²/2",
            "U = r_w·γ_w·h_w·L_b/2",
            "F_o = ΣM_hold/ΣM_tip",
            "F_s = (N·tan δ_b + c_b·L_b)/T",
            "p_t = N/L_b·(1 + 6·e/L_b)",
        ),
        assumptions=(
            "Coulomb's active pressure, by Mononobe and Okabe with an earthquake. The extra force of the earthquake acts at half the height.",
            "The water below the base falls to zero at the toe.",
            "N and T are the forces square to the dipping base and along it.",
            "No passive pressure in front of the toe and no live load on the wall count.",
        ),
        limitations=(
            SCOPE,
            "IS 14458 asks for 2.0 and 1.5 against overturning and sliding, 1.5 and 1.0 with an earthquake, and 1.25 against uplift.",
            "The slip of the whole hillside below the wall is a separate check (1.5 static, 1.0 with an earthquake).",
            "The wall sections themselves, and the standard walls of Table 3, are not checked here.",
            "The base should lie at least 500 mm below the side drain.",
        ),
        sources=(
            is14458_2("5.1 and 5.2", "Loads, water pressure and safety factors."),
            is14458_2("6.1 to 6.4", "Depth, dip of the base and batter of the back."),
            statics,
        ),
        related=(
            "mechanical/C-9401",
            "mechanical/C-9404",
            "mechanical/C-9405",
            "mechanical/C-9407",
        ),
        formula=_formula,
    )
)
