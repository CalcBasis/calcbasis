"""mechanical/Q-5107 — pump that starts into an empty pipeline."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FILLING, G, circle, scope_error

CALC_ID = "mechanical/Q-5107"


def _formula(v, ctx):
    top, duty, height = v["shutoff_head"], v["duty_flow"] / 3600.0, v["static_height"]
    if v["duty_head"] >= top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head at zero flow must be above the duty head.",
            hint="Check the pump curve.",
        )
    if top <= height:
        raise scope_error(
            CALC_ID, "the pump cannot lift the water to the end of the line.", "Take a pump with more head."
        )
    if height > v["length"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pipe is shorter than its height.", hint="Check length and height."
        )
    area = circle(v["diameter"])
    pump = (top - v["duty_head"]) / duty**2
    unit = 1.0 / (2.0 * G * area**2)  # velocity head per (m³/s)²
    fixed = 1.0 + v["station_loss"]
    pipe = v["friction_factor"] * v["length"] / (v["diameter"] / 1000.0)

    def flow(share):
        return math.sqrt((top - height * share) / (pump + unit * (fixed + pipe * share)))

    start, end = flow(0.0), flow(1.0)
    # Simpson's rule for 1/Q; the integrand is smooth because the head never reaches zero
    n = 400
    total = 1.0 / start + 1.0 / end + sum((4.0 if i % 2 else 2.0) / flow(i / n) for i in range(1, n))
    volume = area * v["length"]
    out = {
        "start_flow": 3600.0 * start,
        "start_flow_ratio": start / duty,
        "final_flow": 3600.0 * end,
        "filling_time": volume * total / (3.0 * n) / 60.0,
        "fill_volume": volume,
        "fill_velocity": start / area,
        "throttle_head": max(0.0, v["duty_head"] - unit * fixed * duty**2),
    }
    if v["largest_flow"] is not None and out["start_flow"] > v["largest_flow"]:
        ctx.warn(
            "runout", "At the start the pump runs beyond the end of its curve: it cavitates, so throttle the start."
        )
    powers = [v["shutoff_power"], v["duty_power"]]
    if (powers[0] is None) != (powers[1] is None) or (v["motor_power"] is not None and powers[0] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the power needs shutoff_power and duty_power.",
            hint="Both come from the pump curve.",
        )
    if powers[0] is not None:
        at = [powers[0] + (powers[1] - powers[0]) * q / duty for q in (start, end)]
        if at[0] <= 0.0:
            raise scope_error(
                CALC_ID, "the straight power line falls below zero at the start.", "Leave the powers out."
            )
        out["start_power"] = at[0]
        if v["motor_power"] is not None:
            out["motor_load"] = max(at) / v["motor_power"]
            if out["motor_load"] > 1.0:
                ctx.warn("motor_overload", "The motor is overloaded: throttle the start, or take a larger motor.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump that starts into an empty pipeline",
        version="1.0.0",
        summary="Flow and shaft power of a pump just after it starts into an empty rising pipeline, the time to fill the line, the flow when it is full, and the pressure that a throttle valve must take to hold the duty flow meanwhile.",
        keywords=(
            "pipeline filling",
            "pump start empty pipe",
            "pump runout",
            "motor overload start",
            "line filling time",
            "空管起动",
            "充水时间",
            "电机过载",
            "管道充水",
            "泵超流量",
        ),
        inputs=(
            Param(
                "shutoff_head",
                "Head of the pump at zero flow.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("duty_flow", "Duty flow.", unit="m**3/h", symbol="Q_n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "duty_head",
                "Head of the pump at the duty flow.",
                unit="m",
                symbol="H_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "static_height",
                "Height of the pipe end above the water of the suction side.",
                unit="m",
                symbol="z",
                hard_min=0.0,
            ),
            Param("length", "Length of the pipeline.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Inner diameter of the pipeline.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor.",
                symbol="f",
                required=False,
                default=0.02,
                default_reason="usual for water in a commercial pipe",
                hard_min=0.005,
                hard_max=0.2,
            ),
            Param(
                "station_loss",
                "Loss factor of the fittings in the station, with the velocity in the pipeline.",
                symbol="ζ",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
            Param(
                "largest_flow",
                "Largest flow on the curve of the maker.",
                unit="m**3/h",
                symbol="Q_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shutoff_power",
                "Shaft power at zero flow.",
                unit="kW",
                symbol="P_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duty_power",
                "Shaft power at the duty flow.",
                unit="kW",
                symbol="P_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_power",
                "Rated power of the motor.",
                unit="kW",
                symbol="P_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("start_flow", "Flow just after the start.", "m**3/h", "Q_a"),
            Output("start_flow_ratio", "Flow at the start over the duty flow.", "1", "r_Q"),
            Output("final_flow", "Flow when the line is full.", "m**3/h", "Q_e"),
            Output("filling_time", "Time to fill the line.", "min", "t_f"),
            Output("fill_volume", "Volume of the pipeline.", "m**3", "V"),
            Output("fill_velocity", "Velocity of the water front at the start.", "m/s", "c_a"),
            Output("throttle_head", "Head that a valve must take at the start to hold the duty flow.", "m", "h_v"),
            Output("start_power", "Shaft power just after the start.", "kW", "P_a"),
            Output("motor_load", "The larger of the power at the start and at the end over the rated power.", "1", "y"),
        ),
        formulas=(
            "H = H_0 − (H_0 − H_n)·(Q/Q_n)²",
            "H = z·x/L + (1 + ζ + f·x/D)·c²/(2·g)",
            "t_f = ∫ A/Q(x) dx from 0 to L",
            "P = P_0 + (P_n − P_0)·Q/Q_n",
        ),
        assumptions=(
            "The pipeline rises evenly from the pump to its end, and the air leaves freely.",
            "The water front fills the whole section, and the inertia of the water is neglected.",
            "The head curve is a parabola and the power curve a straight line.",
        ),
        limitations=(
            "A line with high and low points fills otherwise and needs air valves: use mechanical/P-336 for them.",
            "When the front reaches the end or a high point the flow drops suddenly, which causes a pressure surge.",
            "Beyond the end of its curve the pump delivers less than the parabola says.",
        ),
        sources=(FILLING,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-2003",
            "mechanical/P-336",
            "mechanical/P-341",
            "mechanical/Q-3106",
        ),
        formula=_formula,
    )
)
