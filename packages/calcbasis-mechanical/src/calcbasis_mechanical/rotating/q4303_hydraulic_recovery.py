"""mechanical/Q-4303 — hydraulic power recovery turbine on a pump train."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE

CALC_ID = "mechanical/Q-4303"


def _formula(v, ctx):
    fall = v["inlet_pressure"] - v["outlet_pressure"]
    if fall <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pressure must fall over the turbine.", hint="Check the pressures."
        )
    liquid = v["turbine_flow"] / 3600.0 * fall
    power = liquid * v["turbine_efficiency"] * v["clutch_efficiency"]
    out = {
        "recovered_power": power,
        "recovered_share": power / v["pump_power"],
        "motor_power": v["pump_power"] - power,
        "liquid_power": liquid,
        "idle_flow": v["idle_flow_share"] * v["turbine_flow"],
    }
    if power > v["pump_power"]:
        ctx.warn(
            "motor_drives_back",
            "The turbine gives more than the pump takes: the motor runs as a generator or the set races.",
        )
    if (v["energy_price"] is not None or v["extra_cost"] is not None) and v["hours"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: the saving needs hours.", hint="Give the running hours per year.")
    if v["extra_cost"] is not None and v["energy_price"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: the payback needs energy_price.", hint="Give the price per kWh.")
    if v["hours"] is not None:
        out["yearly_energy"] = power * v["hours"] / v["motor_efficiency"]
        if v["energy_price"] is not None:
            out["yearly_saving"] = out["yearly_energy"] * v["energy_price"]
            if v["extra_cost"] is not None:
                if out["yearly_saving"] <= 0.0:
                    raise CalcError(
                        "invalid_value", f"{CALC_ID}: there is no saving to pay back.", hint="Check hours and price."
                    )
                out["payback"] = v["extra_cost"] / out["yearly_saving"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic power recovery turbine on a pump train",
        version="1.0.0",
        summary="Power that a hydraulic turbine takes from a liquid that falls from high to low pressure, the share of the pump power that it covers, the load left for the motor, the flow at which it stops helping, and the yearly saving.",
        keywords=(
            "hydraulic power recovery turbine",
            "HPRT",
            "energy recovery liquid",
            "overrunning clutch",
            "letdown turbine",
            "液力回收透平",
            "能量回收",
            "贫富液",
            "超速离合器",
        ),
        inputs=(
            Param(
                "turbine_flow",
                "Flow of liquid through the turbine.",
                unit="m**3/h",
                symbol="Q_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Pressure before the turbine.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("outlet_pressure", "Pressure behind the turbine.", unit="kPa", symbol="p_2", hard_min=0.0),
            Param(
                "turbine_efficiency",
                "Efficiency of the turbine.",
                symbol="η_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "pump_power",
                "Shaft power of the pump that it helps.",
                unit="kW",
                symbol="P_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clutch_efficiency",
                "Efficiency of clutch and bearings.",
                symbol="η_c",
                required=False,
                default=1.0,
                default_reason="losses neglected",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "idle_flow_share",
                "Flow at which the turbine gives no power, over the design flow.",
                symbol="s_0",
                required=False,
                default=0.4,
                default_reason="usual for a pump that runs as a turbine",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="shaft energy counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_max=8784.0,
            ),
            Param(
                "energy_price",
                "Price of the energy, in any currency per kWh.",
                unit="1/(kW*hour)",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "extra_cost",
                "Extra cost of the turbine, in the same currency.",
                symbol="K",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("recovered_power", "Power that reaches the pump shaft.", "kW", "P_t"),
            Output("recovered_share", "Share of the pump power.", "1", "r"),
            Output("motor_power", "Shaft power left for the motor.", "kW", "P_m"),
            Output("liquid_power", "Power in the liquid that falls.", "kW", "P_h"),
            Output("idle_flow", "Flow below which the clutch should let go.", "m**3/h", "Q_0"),
            Output("yearly_energy", "Electric energy saved per year.", "kW*hour", "E"),
            Output("yearly_saving", "Saving per year, in the currency of the price.", "1", "S"),
            Output("payback", "Time in which the extra cost comes back.", "year", "t_p"),
        ),
        formulas=(
            "P_h = Q_t·(p_1 − p_2), P_t = P_h·η_t·η_c",
            "P_m = P_p − P_t, r = P_t/P_p",
            "E = P_t·t/η_m, S = E·c, t_p = K/S",
        ),
        assumptions=(
            "The liquid stays liquid in the turbine.",
            "The turbine runs at its design flow during the hours.",
        ),
        limitations=(
            "Gas that comes out of solution adds power but needs a turbine made for it.",
            "The motor must still be able to start the pump alone.",
            "The idle flow depends on the machine; take it from its curve.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-9001",
            "mechanical/Q-9004",
            "mechanical/Q-1201",
        ),
        formula=_formula,
    )
)
