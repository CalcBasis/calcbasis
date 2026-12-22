"""mechanical/F-9114 — working point of an air motor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-9114"

ATLAS_COPCO_MOTORS = Source(
    title="Air motors technical guide: performance",
    publisher="Atlas Copco",
    license_status="method_cited",
    url="https://www.atlascopco.com/en-ca/itba/industry-solutions/airmotors/technicalguide/performance",
    note="Read for the straight line of torque over speed at constant pressure, the greatest power at about half the free "
    "speed, the stall torque of about twice the torque there, P = π·M·n/30, and the air consumption that is highest at "
    "free speed.",
)


def _formula(v, ctx):
    free, peak = v["free_speed"], v["maximum_power"]
    ratio, eta = v["gear_ratio"], v["gear_efficiency"]
    best = 30000.0 * peak / (math.pi * 0.5 * free)
    stall = 2.0 * best
    torque = v["load_torque"] / (ratio * eta)
    if torque >= stall:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is larger than the stall torque of the motor. No result is returned.",
            hint="Take a larger motor or a higher gear ratio.",
        )
    share = torque / stall
    speed = free * (1.0 - share)
    power = math.pi * torque * speed / 30000.0
    out = {
        "motor_speed": speed,
        "load_speed": speed / ratio,
        "motor_torque": torque,
        "power": power,
        "stall_torque": stall,
        "torque_at_maximum_power": best,
        "load_share": share,
        "best_gear_ratio": v["load_torque"] / (best * eta),
        "power_share": power / peak,
    }
    if share > 0.5 * (1.0 + 1e-9):
        ctx.warn(
            "beyond_best_point", "The motor runs below half its free speed: small changes of the load slow it a lot."
        )
    if v["starting_torque"] is not None and torque > v["starting_torque"] * (1.0 + 1e-9):
        ctx.warn(
            "may_not_start", "The load is above the least starting torque: the motor may not start in every position."
        )
    full, still = v["free_speed_consumption"], v["standstill_consumption"]
    if full is not None:
        still = 0.0 if still is None else still
        air = still + (full - still) * speed / free
        out["air_consumption"] = air
        if power > 0.0:
            out["specific_consumption"] = air / 60.0 / power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air motor working point: speed, torque and air consumption",
        version="1.0.0",
        summary=(
            "Speed, torque and power at which an air motor settles under a load, from its free speed and greatest "
            "power, with the stall torque, the gear ratio that makes best use of the motor and the air it takes."
        ),
        keywords=(
            "air motor speed torque",
            "air motor working point",
            "vane air motor selection",
            "stall torque air motor",
            "air motor consumption",
            "气动马达 转速 扭矩",
            "气马达 工作点",
            "气动马达选型",
            "气动马达 耗气量",
            "堵转扭矩 气动马达",
        ),
        inputs=(
            positive("maximum_power", "Greatest power of the motor at the working pressure.", "kW", "P_max"),
            positive("free_speed", "Speed without load at that pressure.", "rpm", "n_0", hard_max=1000000.0),
            Param("load_torque", "Torque of the load.", unit="N*m", symbol="T_L", hard_min=0.0),
            positive(
                "gear_ratio",
                "Motor speed over load speed.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="no gear",
            ),
            Param(
                "gear_efficiency",
                "Efficiency of the gear.",
                symbol="η_G",
                required=False,
                default=1.0,
                default_reason="no gear",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("starting_torque", "Least starting torque of the motor.", "N*m", "T_A", required=False),
            positive(
                "free_speed_consumption", "Air consumption at free speed, as free air.", "L/min", "Q_0", required=False
            ),
            Param(
                "standstill_consumption",
                "Air consumption at standstill under pressure.",
                unit="L/min",
                symbol="Q_s",
                required=False,
                hard_min=0.0,
            ),
        ),
        checks=(
            Check(
                "consumption_order",
                "hard",
                "The consumption at standstill needs, and cannot exceed, the one at free speed.",
                lambda v: (
                    v["standstill_consumption"] is None
                    or (
                        v["free_speed_consumption"] is not None
                        and v["standstill_consumption"] <= v["free_speed_consumption"]
                    )
                ),
                hint="Give free_speed_consumption too; it is the largest value of the curve.",
            ),
        ),
        outputs=(
            Output("motor_speed", "Speed of the motor under the load.", "rpm", "n"),
            Output("load_speed", "Speed of the load.", "rpm", "n_L"),
            Output("motor_torque", "Torque at the motor.", "N*m", "T"),
            Output("power", "Power of the motor.", "kW", "P"),
            Output("stall_torque", "Torque at which the motor stops.", "N*m", "T_H"),
            Output("torque_at_maximum_power", "Torque at the greatest power.", "N*m", "T_P"),
            Output("load_share", "Torque over stall torque.", "1", "x_T"),
            Output("best_gear_ratio", "Gear ratio at which the motor gives its greatest power.", "1", "i_o"),
            Output("power_share", "Power over greatest power.", "1", "x_P"),
            Output("air_consumption", "Air consumption at this speed, as free air.", "L/min", "Q"),
            Output("specific_consumption", "Air for each kilowatt-second of work.", "L/kJ", "q"),
        ),
        formulas=(
            "T_P = P_max/[2π·(n_0/2)], T_H = 2·T_P",
            "T = T_L/(i·η_G), x_T = T/T_H",
            "n = n_0·(1 − x_T), n_L = n/i",
            "P = 2π·n·T, x_P = P/P_max",
            "i_o = T_L/(T_P·η_G)",
            "Q = Q_s + (Q_0 − Q_s)·n/n_0, q = Q/P",
        ),
        assumptions=(
            (
                "The torque falls in a straight line from standstill to the free speed; the greatest power lies "
                "at half the free speed."
            ),
            ("The air consumption grows in a straight line with the speed."),
            ("The pressure at the motor stays constant."),
        ),
        limitations=(
            ("Motors with a speed governor have a flatter curve and do not follow this law."),
            ("Take the power and the free speed for the pressure at the inlet of the motor, not at the compressor."),
            ("Long running near standstill or without load wears the vanes."),
        ),
        sources=(ATLAS_COPCO_MOTORS,),
        related=(
            "mechanical/F-2204",
            "mechanical/F-9001",
            "mechanical/F-9304",
        ),
        formula=_formula,
    )
)
