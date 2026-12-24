"""mechanical/Q-1105 — power of a pump with speed control, throttling and bypass."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, SIMILARITY, G, scope_error

CALC_ID = "mechanical/Q-1105"


def _formula(v, ctx):
    static, top, q1, h1 = v["static_head"], v["shutoff_head"], v["full_flow"], v["full_head"]
    if not static <= h1 < top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head at full flow must lie between the static head and the head at zero flow.",
            hint="The operating point is where the falling pump curve meets the rising system curve.",
        )
    share = v["flow"] / q1
    if share > 1.0 + 1e-9:
        raise scope_error(CALC_ID, "the wanted flow is above the full flow.", "Flow control can only reduce the flow.")

    def shaft(flow_share: float, head: float, x: float) -> float:
        efficiency = v["full_efficiency"] * x * (2.0 - x)
        return v["density"] * G * flow_share * q1 / 3600.0 * head / efficiency / 1000.0

    system = static + (h1 - static) * share**2
    ratio = math.sqrt((system + (top - h1) * share**2) / top)
    trimmed = shaft(share, system, share / ratio)
    throttled = shaft(share, top - (top - h1) * share**2, share)
    run_out = math.sqrt((top - system) / (top - h1))
    speed = trimmed / v["converter_efficiency"]
    out = {
        "speed_power": speed,
        "throttle_power": throttled,
        "trim_power": trimmed,
        "speed_ratio": ratio,
        "bypass_pump_flow": run_out * q1,
        "saving": throttled - speed,
    }
    if run_out < 1.8:
        out["bypass_power"] = shaft(run_out, system, run_out)
    else:
        ctx.warn(
            "bypass_run_out",
            f"With an open bypass the pump would run at {run_out:.3g} times its best flow, beyond any usual curve. "
            "No power is given for it.",
        )
    if v["hours"] is not None:
        out["annual_saving"] = out["saving"] * v["hours"]
    if share < 0.3:
        ctx.warn("low_flow", "With a throttle valve the pump runs below 30 % of its best flow; check the minimum flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power of a pump with speed control, throttling and bypass",
        version="1.0.0",
        summary="Compares the shaft power of a centrifugal pump that must give less than its full flow, with speed control or a trimmed impeller, with a throttle valve and with a bypass, and the energy that the best way saves.",
        keywords=(
            "flow control comparison",
            "throttling losses",
            "bypass control",
            "variable speed savings",
            "pump energy saving",
            "节流调节",
            "旁通调节",
            "变速调节",
            "能耗对比",
            "水泵节能",
        ),
        inputs=(
            Param("static_head", "Static head of the system.", unit="m", symbol="H_s", hard_min=0.0),
            Param(
                "shutoff_head",
                "Head of the pump at zero flow.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_flow",
                "Flow of the operating point without control, taken as the best point.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("full_head", "Head of that point.", unit="m", symbol="H_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "full_efficiency",
                "Efficiency at that point.",
                symbol="η_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flow",
                "Wanted flow, not above the full flow.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "converter_efficiency",
                "Efficiency of the frequency converter.",
                symbol="η_c",
                required=False,
                default=1.0,
                default_reason="losses of the converter not counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hours",
                "Running hours per year at this flow.",
                unit="hour",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_power", "Power with speed control, with the loss of the converter.", "kW", "P_n"),
            Output("throttle_power", "Shaft power with a throttle valve.", "kW", "P_v"),
            Output("bypass_power", "Shaft power with a bypass back to the suction side.", "kW", "P_b"),
            Output("trim_power", "Shaft power with an impeller trimmed for this flow.", "kW", "P_D"),
            Output("speed_ratio", "Speed or diameter over the full one.", "1", "r_N"),
            Output("bypass_pump_flow", "Flow of the pump with the bypass open.", "m**3/h", "Q_b"),
            Output("saving", "Power saved by speed control against the throttle valve.", "kW", "ΔP"),
            Output("annual_saving", "Energy saved per year against the throttle valve.", "kW*hour", "ΔE"),
        ),
        formulas=(
            "H_sys = H_s + (H_1 − H_s)·(Q/Q_1)², H_pump = H_0·r_N² − (H_0 − H_1)·(Q/Q_1)²",
            "η(x) = η_1·x·(2 − x), x = Q/(r_N·Q_1)",
            "P = ρ·g·Q·H/η(x), P_n = P_D/η_c",
            "Q_b = Q_1·√[(H_0 − H_sys)/(H_0 − H_1)]",
            "ΔP = P_v − P_n, ΔE = ΔP·t_a",
        ),
        assumptions=(
            "The head falls and the friction rises with the square of the flow.",
            "The efficiency follows a parabola that is zero at no flow and best at the full flow, and moves with the speed by the similarity laws.",
            "The bypass leads back to the suction side and takes the head of the system at the pump.",
        ),
        limitations=(
            "The curve of the real efficiency is flatter. Put points of the maker's curve into mechanical/Q-1201 when the money at stake is large.",
            "The motor loses some efficiency at low load, which is not counted.",
            "A trimmed impeller cannot go back to the full flow.",
        ),
        sources=(
            CURVE,
            SIMILARITY,
        ),
        related=(
            "mechanical/Q-2003",
            "mechanical/Q-2004",
            "mechanical/P-341",
            "mechanical/Q-1101",
        ),
        formula=_formula,
    )
)
