"""mechanical/F-4411 — signal, dead band and ramp of a proportional valve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

PM_VALVE_SPEC = Source(
    title="How to interpret valve specifications",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics/hydraulic-valves/article/21885091/how-to-interpret-valve-specifications",
    note="Read for the overlap of the spool: less than 3 % for servo valves, more for proportional valves, and for the "
    "movement of the spool before the valve opens.",
)
RAMP = Source(
    title="CalcBasis derivation: straight valve curve with a dead band, steady acceleration",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)

CALC_ID = "mechanical/F-4411"


def _formula(v, ctx):
    lap, full, top = v["overlap"], v["full_signal"], v["full_speed"]
    speed = v["speed"]
    if speed > top * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wanted speed is above the speed with the valve fully open. No result is returned.",
            hint="Take a larger valve; see mechanical/F-4403.",
        )
    if (v["acceleration"] is None) == (v["ramp_time"] is None):
        raise CalcError(
            "missing_input" if v["acceleration"] is None else "invalid_value",
            f"{CALC_ID}: give either the acceleration or the ramp time of the amplifier.",
            hint="ramp_time is the time the amplifier takes from 0 to the full signal.",
        )
    jump = lap * full
    signal = jump + (full - jump) * speed / top
    span = full - jump if v["dead_band_compensated"] == "yes" else full
    opening = full - jump  # signal between the edge of the dead band and full speed
    if v["acceleration"] is not None:
        rate = v["acceleration"] * opening / top  # V/s
    else:
        rate = span / v["ramp_time"]
    acceleration = rate * top / opening
    moving = speed / acceleration
    dead = 0.0 if v["dead_band_compensated"] == "yes" else jump / rate
    out = {
        "signal": signal,
        "dead_band_signal": jump,
        "ramp_setting": span / rate,
        "acceleration_used": acceleration / 1000.0,
        "time_to_speed": moving,
        "distance_to_speed": speed * moving / 2.0,
        "dead_time": dead,
        "total_time": moving + dead,
        "speed_per_volt": top / opening,
    }
    if lap < 0.03 and v["dead_band_compensated"] == "yes" and lap > 0.0:
        ctx.warn(
            "small_overlap",
            "An overlap below 3 % belongs to a servo valve; compensating it too much makes the axis hunt.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Proportional valve signal: dead band jump, ramp time and ramp distance",
        version="1.0.0",
        summary=(
            "Command signal for a wanted speed through a proportional valve with overlap, the jump that skips its "
            "dead band, and the ramp of the amplifier for a given acceleration with the time and the distance the "
            "cylinder needs to reach the speed or to stop."
        ),
        keywords=(
            "proportional valve ramp time",
            "dead band compensation proportional valve",
            "amplifier card ramp setting",
            "command signal proportional valve",
            "deceleration distance proportional valve",
            "比例阀 死区补偿",
            "比例阀 斜坡时间",
            "比例放大板 设定",
            "比例阀 控制电压",
            "比例阀 减速距离",
        ),
        inputs=(
            positive("speed", "Wanted speed of the cylinder.", "mm/s", "v"),
            positive("full_speed", "Speed with the full signal, at the pressures of this movement.", "mm/s", "v_max"),
            Param(
                "overlap",
                "Dead band: share of the signal at which the valve begins to open.",
                symbol="x_0",
                hard_min=0.0,
                hard_max=0.9,
            ),
            positive("acceleration", "Wanted acceleration or deceleration.", "mm/s**2", "a", required=False),
            positive(
                "ramp_time", "Ramp time set on the amplifier, from 0 to the full signal.", "s", "t_R", required=False
            ),
            Param(
                "dead_band_compensated",
                "yes: the amplifier jumps over the dead band. no: it does not.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="usual amplifier",
            ),
            positive(
                "full_signal",
                "Full command signal.",
                "V",
                "U_max",
                required=False,
                default=10.0,
                default_reason="0 to 10 V",
            ),
        ),
        outputs=(
            Output("signal", "Signal at the valve for the wanted speed.", "V", "U"),
            Output("dead_band_signal", "Signal at which the valve begins to open; the jump to set.", "V", "U_0"),
            Output("ramp_setting", "Ramp time to set, from 0 to the full command.", "s", "t_r"),
            Output("acceleration_used", "Acceleration on this ramp.", "m/s**2", "a_r"),
            Output("time_to_speed", "Time from the first movement to the wanted speed.", "s", "t_v"),
            Output("distance_to_speed", "Distance on the ramp, the same for stopping.", "mm", "s_v"),
            Output("dead_time", "Time in which the signal rises and nothing moves.", "s", "t_0"),
            Output("total_time", "Time from the command to the wanted speed.", "s", "t_t"),
            Output("speed_per_volt", "Speed gained per volt behind the dead band.", "mm/(s*V)", "K_v"),
        ),
        formulas=(
            "U_0 = x_0·U_max",
            "U = U_0 + (U_max − U_0)·v/v_max",
            "K_v = v_max/(U_max − U_0)",
            "dU/dt = a/K_v, or U_R/t_R with a given ramp",
            "U_R = U_max − U_0 with the jump, U_max without it",
            "t_r = U_R/(dU/dt), a_r = K_v·dU/dt",
            "t_v = v/a_r, s_v = v·t_v/2",
            "t_0 = 0 with the jump, U_0/(dU/dt) without it, t_t = t_0 + t_v",
        ),
        assumptions=(
            (
                "Behind the dead band the speed grows in a straight line with the signal, and the cylinder "
                "follows the valve at once."
            ),
        ),
        limitations=(
            ("A valve with a progressive spool is not straight: read its signal from the flow curve."),
            ("When the load pushes, or the pressure changes on the way, the speed at full signal changes too."),
            ("The ramp must not be shorter than the natural frequency of the axis allows, see mechanical/F-8307."),
        ),
        sources=(
            RAMP,
            PM_VALVE_SPEC,
        ),
        related=(
            "mechanical/F-4403",
            "mechanical/F-8307",
            "mechanical/F-8301",
        ),
        formula=_formula,
    )
)
