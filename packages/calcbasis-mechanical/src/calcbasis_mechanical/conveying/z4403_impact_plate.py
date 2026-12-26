"""mechanical/Z-4403 — impact plate at a belt transfer: rebound and landing on the next belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IMPACT_PLATE, PLATE_REBOUND, G, scope_error

CALC_ID = "mechanical/Z-4403"


def _formula(v, ctx):
    speed, radius, bounce = v["belt_speed"], v["pulley_radius"], v["restitution"]
    top = min(1.0, speed**2 / (G * radius))  # cosine of the angle at which the grain leaves
    sine = math.sqrt(1.0 - top**2)
    way = v["plate_distance"] - radius * sine
    if v["plate_distance"] <= radius:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the plate stands inside the pulley.", hint="Raise plate_distance."
        )
    level, down = speed * top, speed * sine
    time = way / level
    fall = down * time + G * time**2 / 2.0
    height = v["drop_height"] - radius * (1.0 - top) - fall
    if height < 0.0:
        raise scope_error(
            CALC_ID, "the grain lands on the next belt before it reaches the plate.", "Move the plate closer."
        )
    down += G * time
    back = bounce * level
    last = math.sqrt(down**2 + 2.0 * G * height)
    out = {
        "leaving_angle": math.degrees(math.acos(top)),
        "flight_length": way,
        "impact_drop": fall,
        "impact_height": height,
        "impact_speed": math.hypot(level, down),
        "impact_angle": math.degrees(math.atan2(level, down)),
        "rebound_speed": math.hypot(back, down),
        "landing_distance": back * (last - down) / G,
        "landing_speed": math.hypot(back, last),
        "fall_speed": last,
    }
    if v["mass_flow"] is not None:
        flow = v["mass_flow"] / 3.6
        out["plate_force"] = flow * (1.0 + bounce) * level
        if v["next_speed"] != 0.0:
            out["speed_up_power"] = flow * v["next_speed"] * (v["next_speed"] + back) / 1000.0
    if out["landing_distance"] > v["plate_distance"] - radius:
        ctx.warn("lands_below_pulley", "The grain lands below the head pulley.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impact plate at a belt transfer: rebound and landing on the next belt",
        version="1.0.0",
        summary="Flight of a grain from the head pulley to an upright plate, its speed and height there, the rebound with a coefficient of restitution, and place, speed and energy with which it lands on the next belt.",
        keywords=(
            "impact plate",
            "damping plate",
            "deflector plate",
            "rebound",
            "coefficient of restitution",
            "transfer point",
            "挡板",
            "缓冲板",
            "反弹",
            "恢复系数",
            "落点",
            "转载点",
        ),
        inputs=(
            Param("belt_speed", "Speed of the belt.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pulley_radius",
                "Radius of the head pulley with belt, to the middle of the stream.",
                unit="m",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_distance",
                "Distance of the plate from the middle of the pulley.",
                unit="m",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drop_height",
                "Height of the top of the pulley, middle of the stream, above the next belt.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "restitution",
                "Coefficient of restitution of material and plate.",
                symbol="ε",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "next_speed",
                "Speed of the next belt, positive if it runs on in the same direction.",
                unit="m/s",
                symbol="v_n",
                required=False,
                default=0.0,
                default_reason="not given",
            ),
            Param("mass_flow", "Flow.", unit="t/h", symbol="Q", required=False, hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("leaving_angle", "Angle past the top of the pulley at which the grain leaves.", "deg", "φ_1"),
            Output("flight_length", "Level way from there to the plate.", "m", "x_2"),
            Output("impact_drop", "Fall from there to the hit.", "m", "y_2"),
            Output("impact_height", "Height of the hit above the next belt.", "m", "h_2"),
            Output("impact_speed", "Speed at the hit.", "m/s", "v_2"),
            Output("impact_angle", "Angle between path and plate.", "deg", "φ_2"),
            Output("rebound_speed", "Speed after the hit.", "m/s", "v_r"),
            Output("landing_distance", "Distance of the landing from the plate, back towards the pulley.", "m", "x_3"),
            Output("landing_speed", "Speed at the landing.", "m/s", "v_3"),
            Output("fall_speed", "Vertical speed at the landing.", "m/s", "v_3y"),
            Output("plate_force", "Mean force on the plate.", "N", "F_P"),
            Output("speed_up_power", "Power to bring the material to the speed of the next belt.", "kW", "P_n"),
        ),
        formulas=(
            "cos φ_1 = min(1, v²/(g·R)), x_2 = d_1 − R·sin φ_1, t_2 = x_2/(v·cos φ_1)",
            "y_2 = v·sin φ_1·t_2 + g·t_2²/2, h_2 = H − R·(1 − cos φ_1) − y_2",
            "v_2 = √(v_x² + v_y²), tan φ_2 = v_x/v_y, v_r = √((ε·v_x)² + v_y²)",
            "v_3y = √(v_y² + 2·g·h_2), x_3 = ε·v_x·(v_3y − v_y)/g",
            "F_P = Q/3.6·(1 + ε)·v_x, P_n = Q/3600·v_n·(v_n + ε·v_x)",
        ),
        assumptions=(
            "Single grains without drag. The belt arrives level and the grain does not slip on it.",
            "The plate is upright, square to the belt and smooth: the fall is not braked.",
        ),
        limitations=(
            "A dense stream does not bounce like single grains: it forms a cushion and slides down the plate. Then set the restitution near zero.",
            "The restitution depends on material, size and moisture. The paper used 0.5.",
        ),
        sources=(
            IMPACT_PLATE,
            PLATE_REBOUND,
        ),
        related=(
            "mechanical/Z-4401",
            "mechanical/Z-4404",
            "mechanical/Z-4405",
            "mechanical/Z-4408",
        ),
        formula=_formula,
    )
)
