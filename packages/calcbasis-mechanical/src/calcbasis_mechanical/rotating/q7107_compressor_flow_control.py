"""mechanical/Q-7107 — compressor at reduced flow: speed control, suction throttling or recycle."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    GAS_NETWORK,
    HEAT_RATIO,
    IDEAL_GAS,
    KELVIN,
    R_GAS,
    SIMILARITY,
    between,
    bisect,
    isentropic_exponent,
    ordered,
    scope_error,
)

CALC_ID = "mechanical/Q-7107"


def _formula(v, ctx):
    rows, p1, p2 = v["curve"], v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, p1, p2)
    if any(b["flow"] <= a["flow"] or b["work"] >= a["work"] for a, b in zip(rows, rows[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flow must rise and the work fall from row to row.",
            hint="Begin at the surge limit and leave out points on its left.",
        )
    e = isentropic_exponent(v["heat_capacity_ratio"])
    pv = v["compressibility"] * R_GAS * (v["suction_temperature"] + KELVIN) / v["molar_mass"]  # kJ/kg
    if p2 / p1 > 50.0:
        raise scope_error(CALC_ID, "the pressure ratio exceeds 50.", "Treat each casing by itself.")
    if min(r["efficiency"] for r in rows) < 0.1:
        raise scope_error(CALC_ID, "an efficiency lies below 0.1.", "Check the curve.")
    first, last, mass = rows[0]["flow"], rows[-1]["flow"], v["mass_flow"] / 3600.0
    flow = v["mass_flow"] * pv / p1  # m³/h at the suction
    if flow > last * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the wanted flow lies beyond the curve.", "It must be a reduced flow.")

    def needed(ratio, at):
        x = between(rows, at, "efficiency")
        return pv * x / e * (ratio ** (e / x) - 1.0)

    def surplus(at, ratio=p2 / p1):
        return between(rows, at, "work") - needed(ratio, at)

    if surplus(max(flow, first)) < 0.0:
        raise scope_error(
            CALC_ID, "at full speed the machine does not reach the pressure.", "Check the curve and the pressures."
        )
    out = {}
    # speed: the flow over the speed ratio stays on the curve
    slow, fast = flow / last, min(1.0, flow / first)
    at_speed = lambda n: n * n * between(rows, flow / n, "work") - needed(p2 / p1, flow / n)  # noqa: E731
    if at_speed(fast) >= 0.0 and at_speed(slow) <= 0.0:
        n = bisect(at_speed, slow, fast)
        out["speed_ratio"] = n
        out["speed_power"] = mass * needed(p2 / p1, flow / n) / between(rows, flow / n, "efficiency")
    else:
        ctx.warn(
            "speed_not_possible",
            "Speed control alone cannot reach this state: the machine would surge or leave its curve.",
        )
    # throttle: the volume grows as the pressure behind the valve falls
    small, large = max(1.0, first / flow), last / flow  # p_1/p_1t
    lack = lambda x: -surplus(flow * x, p2 / p1 * x)  # noqa: E731
    if lack(large) >= 0.0 and lack(small) <= 0.0:
        x = bisect(lack, small, large)
        at = flow * x
        out["throttled_pressure"] = p1 / x
        out["throttle_power"] = mass * needed(p2 / p1 * x, at) / between(rows, at, "efficiency")
    else:
        ctx.warn("throttling_not_possible", "Suction throttling alone cannot reach this state on the given curve.")
    # recycle: the machine stays where its curve meets the pressures
    if surplus(last) <= 0.0:
        at = bisect(lambda q: -surplus(q), max(flow, first), last)
        out["recycle_share"] = 1.0 - flow / at
        out["recycle_power"] = mass * at / flow * needed(p2 / p1, at) / between(rows, at, "efficiency")
    else:
        ctx.warn("recycle_not_possible", "At these pressures the machine runs beyond the end of its curve.")
    if "speed_power" in out:
        for name in ("throttle", "recycle"):
            if f"{name}_power" in out:
                out[f"{name}_extra"] = out[f"{name}_power"] / out["speed_power"] - 1.0
    if not out:
        raise scope_error(CALC_ID, "none of the three ways reaches this state.", "Give more points of the curve.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressor at reduced flow: speed control, suction throttling or recycle",
        version="1.0.0",
        summary="Power of a centrifugal compressor at a reduced mass flow and unchanged pressures when the speed is lowered, the suction is throttled or gas is sent back, from its curve at full speed, with the new speed, the throttled pressure and the share sent back.",
        keywords=(
            "compressor part load",
            "suction throttling",
            "speed control compressor",
            "recycle",
            "capacity control",
            "压缩机调节",
            "进口节流",
            "变速调节",
            "回流调节",
            "部分负荷",
        ),
        inputs=(
            Param(
                "curve",
                "Curve at full speed from the surge limit on: flow rising, work falling.",
                kind="table",
                fields=(
                    Param("flow", "Flow at the inlet.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("work", "Polytropic work.", unit="kJ/kg", hard_min=0.0, hard_min_exclusive=True),
                    Param("efficiency", "Polytropic efficiency.", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "mass_flow",
                "Mass flow that is wanted.",
                unit="kg/hour",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Absolute suction pressure.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute discharge pressure, held constant.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Suction temperature.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compressibility",
                "Compressibility factor.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_ratio", "Speed over full speed, with speed control.", "1", "n"),
            Output("speed_power", "Gas power with speed control.", "kW", "P_n"),
            Output("throttled_pressure", "Pressure behind the throttle valve.", "kPa", "p_1t"),
            Output("throttle_power", "Gas power with suction throttling.", "kW", "P_t"),
            Output("recycle_share", "Gas sent back, over the gas that the machine moves.", "1", "x_r"),
            Output("recycle_power", "Gas power with recycle.", "kW", "P_r"),
            Output("throttle_extra", "Extra power of throttling over speed control.", "1", "e_t"),
            Output("recycle_extra", "Extra power of recycle over speed control.", "1", "e_r"),
        ),
        formulas=(
            "w = Z·R·T_1/M·η/e·[(p_2/p_1)^(e/η) − 1], e = (k − 1)/k",
            "speed: n²·w_c(Q/n) = w, P_n = m·w/η",
            "throttle: w_c(Q·p_1/p_1t) = w(p_2/p_1t)",
            "recycle: w_c(Q_r) = w, x_r = 1 − Q/Q_r",
        ),
        assumptions=(
            "The curve follows the similarity laws when the speed changes.",
            "Work and efficiency depend only on the flow at the inlet, also behind the throttle valve.",
            "The gas that goes back is cooled to the suction temperature.",
        ),
        limitations=(
            "Inlet guide vanes lie between speed control and throttling; they need the curves of the maker.",
            "Losses of bearings, gear and converter are not included.",
            "Large changes of the speed shift the Mach number and so the curve.",
        ),
        sources=(
            GAS_NETWORK,
            SIMILARITY,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-7103",
            "mechanical/Q-7106",
            "mechanical/Q-7201",
            "mechanical/Q-1105",
        ),
        formula=_formula,
    )
)
