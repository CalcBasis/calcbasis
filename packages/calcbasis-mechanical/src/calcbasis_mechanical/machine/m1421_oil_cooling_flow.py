"""mechanical/M-1421 — oil flow that carries away the heat of a machine."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-1421"
BALANCE = Source(
    title="Heat balance of circulating oil",
    license_status="own_derivation",
    note="In steady running the heat that the housing does not give off leaves with the oil: P = ρ·c·Q·Δt.",
)


def _formula(v, ctx):
    exactly_one(CALC_ID, v, "temperature_rise", "oil_flow")
    if v["input_power"] is not None:
        if v["power_loss"] is not None or v["efficiency"] is None:
            raise CalcError(
                "conflicting_inputs" if v["power_loss"] is not None else "missing_input",
                f"{CALC_ID}: the loss has to come from power_loss, or from input_power and efficiency.",
                hint="Give either power_loss, or both input_power and efficiency.",
            )
        loss = v["input_power"] * (1.0 - v["efficiency"] / 100.0)
    elif v["power_loss"] is not None:
        loss = v["power_loss"]
    else:
        raise CalcError(
            "missing_input", f"{CALC_ID}: no loss is given.", hint="Give power_loss, or input_power and efficiency."
        )
    heat = loss - v["housing_heat"]
    if heat <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the housing gives off {v['housing_heat']:g} kW, not less than the loss of {loss:.4g} kW.",
            hint="Then no oil has to flow for cooling. Check housing_heat.",
        )
    store = v["density"] * v["specific_heat"]  # J/(m³·K)
    if v["oil_flow"] is None:
        rise = v["temperature_rise"]
        flow = heat * 1e3 / (store * rise) * 6e4
    else:
        flow = v["oil_flow"]
        rise = heat * 1e3 / (store * flow / 6e4)
    out = {"flow": flow, "rise": rise, "oil_heat": heat, "loss": loss, "oil_share": 100.0 * heat / loss}
    if v["inlet_temperature"] is not None:
        out["outlet_temperature"] = v["inlet_temperature"] + rise
        if v["highest_temperature"] is not None and out["outlet_temperature"] > v["highest_temperature"] + 1e-9:
            ctx.warn("oil_too_hot", "The oil leaves hotter than allowed. Use more oil or a colder inlet.")
    if v["tank_volume"] is not None:
        out["dwell_time"] = v["tank_volume"] / flow
        out["warm_up_rate"] = loss * 1e3 / (store * v["tank_volume"] / 1e3) * 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil flow to carry away heat",
        version="1.0.0",
        summary="Oil flow of a circulating lubrication for a heat loss and a temperature rise, or the temperature rise for a given flow, "
        "with the time the oil rests in the tank.",
        keywords=(
            "cooling oil flow",
            "lubricating oil quantity",
            "circulating lubrication",
            "oil temperature rise",
            "gearbox oil flow",
            "heat removed by oil",
            "润滑油量",
            "循环润滑",
            "油温升",
            "冷却油流量",
            "带走热量",
        ),
        inputs=(
            optional(
                "power_loss", "Heat that the machine makes. Give this, or input_power and efficiency.", "kW", "P_V"
            ),
            optional("input_power", "Power that goes into the machine.", "kW", "P_1"),
            Param(
                "efficiency",
                "Efficiency of the machine.",
                unit="percent",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "housing_heat",
                "Heat that the housing gives off to the air.",
                unit="kW",
                symbol="P_G",
                default=0.0,
                default_reason="all heat goes into the oil, on the safe side",
                hard_min=0.0,
            ),
            optional(
                "temperature_rise",
                "Temperature rise of the oil in the machine. Give this or oil_flow.",
                "delta_degC",
                "Δt",
            ),
            optional("oil_flow", "Oil flow through the machine.", "L/min", "Q"),
            positive("density", "Density of the oil at the mean temperature.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the oil at the mean temperature.", "J/(kg*K)", "c"),
            Param(
                "inlet_temperature", "Temperature of the oil at the inlet.", unit="degC", symbol="t_1", required=False
            ),
            Param(
                "highest_temperature",
                "Highest temperature of the oil at the outlet.",
                unit="degC",
                symbol="t_max",
                required=False,
            ),
            optional("tank_volume", "Oil in the tank.", "L", "V"),
        ),
        outputs=(
            Output("flow", "Oil flow.", "L/min", "Q_0"),
            Output("rise", "Temperature rise of the oil.", "delta_degC", "Δt_0"),
            Output("outlet_temperature", "Temperature of the oil at the outlet.", "degC", "t_2"),
            Output("oil_heat", "Heat that the oil carries away.", "kW", "P_Q"),
            Output("loss", "Heat of the machine.", "kW", "P_0"),
            Output("oil_share", "Share of the heat that the oil carries away.", "percent", "q"),
            Output("dwell_time", "Time the oil rests in the tank.", "min", "t_V"),
            Output(
                "warm_up_rate",
                "Temperature rise per minute after the start, if only the oil in the tank takes up the heat.",
                "K/min",
                "r",
            ),
        ),
        formulas=(
            "P_0 = P_V or P_1·(1 − η), P_Q = P_0 − P_G",
            "Q_0 = P_Q/(ρ·c·Δt) or Δt_0 = P_Q/(ρ·c·Q)",
            "t_2 = t_1 + Δt_0, q = P_Q/P_0",
            "t_V = V/Q_0, r = P_0/(ρ·c·V)",
        ),
        assumptions=("The machine runs steadily and the oil mixes well.",),
        limitations=(
            "The oil also has to reach the teeth and the bearings; nozzles and pipes are not sized here.",
            "The cooler has to give off the same heat, see its own data sheet.",
            "Gears that dip into oil make extra losses; add them to the power loss.",
        ),
        sources=(BALANCE,),
        related=("mechanical/M-4605", "mechanical/M-3302", "mechanical/F-7101"),
        formula=_formula,
    )
)
