"""mechanical/F-2013 — variable pump with power limiter, pressure cut-off and load sensing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-2013"

POWER_MOTION_CONTROLS = Source(
    title="Pump controls optimize HPU performance",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics/hydraulic-pumps-motors/article/21884547/"
    "pump-controls-optimize-hpu-performance",
    note="Read for what the controls do: full stroke until the set pressure, less flow at higher pressure under a power "
    "limiter, constant pressure difference with load sensing. The page has no numbers.",
)
ENVELOPE = Source(
    title="CalcBasis derivation: envelope of flow and pressure of a variable pump",
    license_status="own_derivation",
    note="Shaft power is pressure times flow over the overall efficiency.",
)


def _formula(v, ctx):
    margin = v["load_sensing_margin"]
    pump_pressure = v["load_pressure"] + margin
    cut_off, power, eta = v["cut_off_pressure"], v["power_limit"], v["pump_efficiency"]
    if pump_pressure >= cut_off:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {pump_pressure:g} bar the pressure cut-off has swung the pump back: it gives no flow. No "
            "result is returned.",
            hint="The load pressure with the load-sensing margin must stay below the cut-off pressure.",
        )
    full = v["displacement"] * v["speed"] * v["volumetric_efficiency"] / 1000.0
    start = 600.0 * power * eta / full
    allowed = min(full, 600.0 * power * eta / pump_pressure) if pump_pressure > 0.0 else full
    flow = allowed if v["flow_demand"] is None else min(allowed, v["flow_demand"])
    if v["flow_demand"] is not None and v["flow_demand"] > allowed * (1.0 + 1e-9):
        ctx.warn(
            "demand_not_met",
            f"The pump gives {allowed:.4g} L/min at this pressure, less than the {v['flow_demand']:g} L/min asked for.",
        )
    return {
        "available_flow": allowed,
        "limiter_start_pressure": min(start, cut_off),
        "flow_at_cut_off": min(full, 600.0 * power * eta / cut_off),
        "full_flow": full,
        "delivered_flow": flow,
        "shaft_power": pump_pressure * flow / (600.0 * eta),
        "margin_loss": margin * flow / 600.0,
        "corner_power": cut_off * full / (600.0 * eta),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Variable pump with power limiter: flow at a pressure and start of the control",
        version="1.0.0",
        summary=(
            "Flow a variable pump still gives at a load pressure when a power limiter and a pressure cut-off act, "
            "the pressure at which the limiter starts, the power of the drive and the loss from the load-sensing "
            "margin."
        ),
        keywords=(
            "constant power control",
            "horsepower limiter",
            "torque limiter pump",
            "pressure compensator",
            "load sensing margin",
            "corner horsepower",
            "pump envelope",
            "恒功率控制",
            "恒功率变量泵",
            "恒压变量泵",
            "负载敏感压差",
            "功率限制",
            "压力切断",
        ),
        inputs=(
            positive("displacement", f"Largest displacement of the pump. {DISPLACEMENT_HINT}", "cm**3/rev", "V_g"),
            positive("speed", "Speed of the pump.", "rpm", "n"),
            positive("power_limit", "Largest shaft power the limiter lets the pump take.", "kW", "P_max"),
            positive("cut_off_pressure", "Pressure at which the pump swings back.", "bar", "p_c"),
            pressure("load_pressure", "Pressure of the load.", "p_L"),
            pressure(
                "load_sensing_margin",
                "Pressure the pump holds above the load.",
                "Δp_LS",
                required=False,
                default=0.0,
                default_reason="pump without load sensing",
            ),
            positive("flow_demand", "Flow the valves ask for.", "L/min", "Q_D", required=False),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="leakage left out; take the value of the catalogue",
            ),
            efficiency(
                "pump_efficiency",
                "Overall efficiency of the pump.",
                "η_t",
                required=False,
                default=1.0,
                default_reason="loss left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("available_flow", "Flow the pump can give at this pressure.", "L/min", "Q_a"),
            Output(
                "limiter_start_pressure", "Pump pressure at which the limiter starts to take flow away.", "bar", "p_s"
            ),
            Output("delivered_flow", "Flow delivered: what is asked for, if the pump can give it.", "L/min", "Q"),
            Output("shaft_power", "Shaft power at that flow.", "kW", "P"),
            Output("margin_loss", "Power lost in the load-sensing margin.", "kW", "P_LS"),
            Output("flow_at_cut_off", "Flow just below the cut-off pressure.", "L/min", "Q_c"),
            Output("full_flow", "Flow at full displacement.", "L/min", "Q_max"),
            Output("corner_power", "Drive power needed without a limiter.", "kW", "P_c"),
        ),
        formulas=(
            "Q_max = V_g·n·η_v",
            "p = p_L + Δp_LS",
            "Q_a = min(Q_max, P_max·η_t/p) for p < p_c",
            "p_s = min(P_max·η_t/Q_max, p_c), Q_c = min(Q_max, P_max·η_t/p_c)",
            "P = p·Q/η_t, P_LS = Δp_LS·Q, P_c = p_c·Q_max/η_t",
        ),
        assumptions=(
            ("The limiter follows the ideal curve p·Q = constant."),
            ("The efficiency is the same over the whole range."),
        ),
        limitations=(
            ("Spring-type limiters follow the curve by two or three straight lines and stay a few per cent below it."),
            ("The efficiency falls at small displacements, so the real flow at high pressure is a little lower."),
        ),
        sources=(
            ENVELOPE,
            POWER_MOTION_CONTROLS,
        ),
        related=(
            "mechanical/F-2001",
            "mechanical/F-2003",
            "mechanical/F-2016",
            "mechanical/F-2305",
        ),
        formula=_formula,
    )
)
