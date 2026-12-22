"""mechanical/F-4307 — loss of a hydraulic system at idle."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

IDLE = Source(
    title="CalcBasis derivation: power of a flow that falls to tank pressure without doing work",
    license_status="own_derivation",
    note="The drop of an open valve grows with the square of the flow, as in its curve in warm oil. No empirical coefficient "
    "is involved.",
)

CALC_ID = "mechanical/F-4307"


def _formula(v, ctx):
    if v["circuit"] == "open_centre":
        if v["pump_flow"] is None or v["valve_drop"] is None or v["valve_flow"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an open centre needs pump_flow, valve_drop and valve_flow.",
                hint="valve_drop is the drop from P to T in the middle position at valve_flow, from the curve of the valve.",
            )
        flow = v["pump_flow"]
        through = v["valve_drop"] * (flow / v["valve_flow"]) ** 2 * v["valves_in_series"]
        level = through + v["back_pressure"]
        out = {"valve_loss": through * flow / 600.0}
    else:
        if v["supply_pressure"] is None or v["leakage"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a closed centre needs supply_pressure and leakage.",
                hint="leakage is the flow the pump still gives: null leakage of the valves plus the pilot and case flows.",
            )
        flow, level = v["leakage"], v["supply_pressure"]
        out = {"valve_loss": (level - v["back_pressure"]) * flow / 600.0}
        if level < v["back_pressure"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the supply pressure lies below the back pressure. No result is returned.",
                hint="Check back_pressure.",
            )
    out["pump_pressure"] = level
    out["idle_flow"] = flow
    out["hydraulic_power"] = level * flow / 600.0
    shaft = out["hydraulic_power"] / v["pump_efficiency"]
    out["shaft_power"] = shaft
    if v["idle_hours"] is not None:
        out["energy_per_year"] = shaft / v["motor_efficiency"] * v["idle_hours"]
        if v["energy_price"] is not None:
            out["cost_per_year"] = out["energy_per_year"] * v["energy_price"]
    least = v["least_pilot_pressure"]
    if least is not None:
        out["pilot_reserve"] = level - least
        if level < least * (1.0 - 1e-9):
            ctx.warn(
                "pilot_pressure_too_low",
                "At idle the pump pressure is too low to shift a pilot-operated valve: fit a "
                "check valve with a spring in the tank line or take the pilot oil from elsewhere.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Idle loss of a hydraulic system: open or closed centre valves",
        version="1.0.0",
        summary=(
            "Pressure and power a pump still needs when nothing moves: with valves that let the oil back to the "
            "tank in their middle position, or with closed valves and a pump that only covers the leakage, with "
            "the energy and its cost over a year."
        ),
        keywords=(
            "open center valve idle loss",
            "tandem center pressure at idle",
            "null leakage servo valve power loss",
            "closed center standby loss",
            "unloading pressure pump",
            "中位卸荷 损失",
            "M型中位 压降",
            "伺服阀 零位泄漏 功率",
            "待机损失 液压站",
            "空载功率 液压",
        ),
        inputs=(
            Param(
                "circuit",
                "open_centre: the oil runs back through the valves. closed_centre: the pump holds pressure and "
                "covers the leakage.",
                kind="choice",
                choices=("open_centre", "closed_centre"),
            ),
            positive("pump_flow", "Flow of the pump, open centre.", "L/min", "Q", required=False),
            positive(
                "valve_drop", "Drop of one valve in the middle position, from its curve.", "bar", "Δp_N", required=False
            ),
            positive("valve_flow", "Flow at which this drop was read.", "L/min", "Q_N", required=False),
            Param(
                "valves_in_series",
                "Valves the oil passes one after the other.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one valve",
                whole=True,
                hard_min=1,
            ),
            positive("supply_pressure", "Pressure the pump holds, closed centre.", "bar", "p_S", required=False),
            positive(
                "leakage", "Null leakage of all valves with pilot flows, closed centre.", "L/min", "Q_L", required=False
            ),
            Param(
                "back_pressure",
                "Pressure in the tank line behind the valves, with filter and cooler.",
                unit="bar",
                symbol="p_T",
                required=False,
                default=0.0,
                default_reason="free return to the tank",
                hard_min=0.0,
            ),
            positive(
                "least_pilot_pressure", "Pressure a pilot-operated valve needs to shift.", "bar", "p_X", required=False
            ),
            Param(
                "pump_efficiency",
                "Overall efficiency of the pump at idle; it is low there.",
                symbol="η_p",
                required=False,
                default=1.0,
                default_reason="pump without losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the electric motor.",
                symbol="η_e",
                required=False,
                default=1.0,
                default_reason="motor without losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("idle_hours", "Hours per year at idle.", "h", "t", required=False),
            positive("energy_price", "Price of one kWh, in your currency.", "1", "c", required=False),
        ),
        outputs=(
            Output("pump_pressure", "Pressure at the pump at idle.", "bar", "p_0"),
            Output("idle_flow", "Flow of the pump at idle.", "L/min", "Q_0"),
            Output("hydraulic_power", "Hydraulic power at idle; all of it becomes heat.", "kW", "P_0"),
            Output("valve_loss", "Part of it that is lost in the valves.", "kW", "P_V"),
            Output("shaft_power", "Power at the pump shaft.", "kW", "P_1"),
            Output("pilot_reserve", "Pump pressure above the pilot pressure needed.", "bar", "Δp_X"),
            Output("energy_per_year", "Electric energy per year at idle.", "kWh", "W"),
            Output("cost_per_year", "Its cost, in the currency of the price.", "1", "C"),
        ),
        formulas=(
            "open centre: p_0 = z·Δp_N·(Q/Q_N)² + p_T, Q_0 = Q",
            "closed centre: p_0 = p_S, Q_0 = Q_L",
            "P_0 = p_0·Q_0, P_V = (p_0 − p_T)·Q_0",
            "P_1 = P_0/η_p",
            "Δp_X = p_0 − p_X",
            "W = P_1·t/η_e, C = c·W",
        ),
        assumptions=(("The state is steady: no valve moves and no accumulator is being charged."),),
        limitations=(
            ("In cold oil the drop of an open centre is higher than in the curve."),
            (
                "Mechanical losses of an unloaded pump are not in the hydraulic power; with a low pressure they "
                "can be the larger part, so take the measured shaft power where you have it."
            ),
        ),
        sources=(
            IDLE,
            MECHANICS,
        ),
        related=(
            "mechanical/F-7101",
            "mechanical/F-4005",
            "mechanical/F-2022",
        ),
        formula=_formula,
    )
)
