"""mechanical/F-8109 — supply systems compared."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8109"

SUPPLY = Source(
    title="CalcBasis derivation: power balance of three ways to supply several consumers",
    license_status="own_derivation",
    note="Each pump delivers its flow at the highest pressure in the system; what the consumers do not use is throttled.",
)


def _formula(v, ctx):
    rows = v["consumers"]
    wanted = sum(row["flow"] for row in rows)
    highest = max(row["load_pressure"] for row in rows)
    if wanted > v["pump_flow"] * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the consumers need {wanted:.4g} L/min, more than the pump gives. No result is returned.",
            hint="Enter only the consumers that move at the same time, or a larger pump.",
        )
    if highest > v["system_pressure"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a load needs more pressure than the system has. No result is returned.",
            hint="system_pressure is the setting of the relief valve or of the pressure control of the pump.",
        )
    sensed = highest + v["margin"]
    if sensed > v["system_pressure"]:
        sensed = v["system_pressure"]
        ctx.warn(
            "margin_is_cut",
            "Load pressure and margin together are above the system pressure: the load-sensing pump stays at its limit.",
        )
    useful = sum(row["flow"] * row["load_pressure"] for row in rows) / 600.0
    powers = {
        "constant_flow": v["system_pressure"] * v["pump_flow"] / 600.0,
        "constant_pressure": v["system_pressure"] * wanted / 600.0,
        "load_sensing": sensed * wanted / 600.0,
    }
    out = {"useful_power": useful, "total_flow": wanted, "load_sensing_pressure": sensed}
    for name, power in powers.items():
        out[f"{name}_input_power"] = power / v["pump_efficiency"]
        out[f"{name}_efficiency"] = useful * v["pump_efficiency"] / power
    out["saving"] = out["constant_flow_input_power"] - out["load_sensing_input_power"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Constant flow, constant pressure or load sensing: power and efficiency compared",
        version="1.0.0",
        summary=(
            "Compares three ways to supply several hydraulic consumers that move at the same time: a fixed pump "
            "with relief valve, a pump with constant pressure and a load-sensing pump, with drive power and "
            "efficiency of each."
        ),
        keywords=(
            "load sensing efficiency",
            "constant pressure system efficiency",
            "fixed pump versus load sensing",
            "load sensing margin loss",
            "energy saving hydraulic supply",
            "负载敏感系统效率",
            "恒压系统",
            "定量泵溢流损失",
            "节能液压系统",
            "容积节流调速",
        ),
        inputs=(
            Param(
                "consumers",
                "Consumers that move at the same time, one row each.",
                kind="table",
                fields=(
                    positive("load_pressure", "Pressure the load needs at the valve.", "bar", "p_i"),
                    positive("flow", "Flow of the consumer.", "L/min", "Q_i"),
                ),
                min_rows=1,
                max_rows=50,
            ),
            positive("pump_flow", "Flow of the pump at full displacement.", "L/min", "Q_P"),
            positive("system_pressure", "Setting of the relief valve or of the pressure control.", "bar", "p_S"),
            positive("margin", "Pressure a load-sensing pump keeps above the highest load.", "bar", "Δp_LS"),
            Param(
                "pump_efficiency",
                "Overall efficiency of the pump, taken the same for all three.",
                symbol="η_P",
                required=False,
                default=1.0,
                default_reason="hydraulic power only",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("constant_flow_efficiency", "Fixed pump with relief valve: efficiency.", "1", "η_1"),
            Output("constant_pressure_efficiency", "Variable pump with constant pressure: efficiency.", "1", "η_2"),
            Output("load_sensing_efficiency", "Load-sensing pump: efficiency.", "1", "η_3"),
            Output("constant_flow_input_power", "Fixed pump: drive power.", "kW", "P_1"),
            Output("constant_pressure_input_power", "Constant pressure: drive power.", "kW", "P_2"),
            Output("load_sensing_input_power", "Load sensing: drive power.", "kW", "P_3"),
            Output("useful_power", "Power at the consumers.", "kW", "P_L"),
            Output("saving", "Drive power load sensing saves against the fixed pump.", "kW", "ΔP"),
            Output("load_sensing_pressure", "Pressure of the load-sensing pump.", "bar", "p_LS"),
            Output("total_flow", "Flow of all consumers.", "L/min", "Q"),
        ),
        formulas=(
            "Q = Σ Q_i, P_L = Σ p_i·Q_i",
            "P_1 = p_S·Q_P/η_P",
            "P_2 = p_S·Q/η_P",
            "p_LS = min(max(p_i) + Δp_LS, p_S), P_3 = p_LS·Q/η_P",
            "η_k = P_L/P_k, ΔP = P_1 − P_3",
        ),
        assumptions=(
            ("The surplus of the fixed pump goes over the relief valve at full system pressure."),
            ("Steady state; leakage only through the efficiency of the pump."),
        ),
        limitations=(
            ("At part load the efficiency of a variable pump falls: enter the value for the working point."),
            ("One load with high pressure and small flow spoils the efficiency of all three, load sensing included."),
            ("For a whole work cycle repeat this for each phase and weigh it with the time: see mechanical/F-8003."),
        ),
        sources=(SUPPLY,),
        related=(
            "mechanical/F-8003",
            "mechanical/F-8008",
            "mechanical/F-2016",
            "mechanical/F-4203",
        ),
        formula=_formula,
    )
)
