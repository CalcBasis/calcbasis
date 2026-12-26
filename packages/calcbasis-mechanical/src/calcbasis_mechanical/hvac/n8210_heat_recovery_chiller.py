"""mechanical/N-8210 — heat that a heat recovery chiller can give off."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-8210"


def _formula(v, ctx):
    load, ratio, power = v["cooling_load"], v["eer"], v["compressor_power"]
    if (ratio is None) == (power is None):
        raise missing(CALC_ID, "the power of the machine is not clear.", "Give eer or compressor_power, not both.")
    if power is None:
        power = load / ratio
    heat = load + power
    recoverable = heat if v["recovery"] == "full" else v["desuperheat_share"] * heat
    demand = v["heat_demand"]
    used = recoverable if demand is None else min(recoverable, demand)
    out = {
        "condenser_heat": heat,
        "recoverable": recoverable,
        "used": used,
        "to_tower": heat - used,
        "power": power,
        "combined_cop": (load + used) / power,
        "heat_cop": used / power,
        "fuel_saved": used / v["boiler_efficiency"],
        "recovery_share": used / heat,
    }
    inlet, outlet = v["water_inlet"], v["water_outlet"]
    if (inlet is None) != (outlet is None):
        raise missing(CALC_ID, "the water is half given.", "Give water_inlet and water_outlet together.")
    if inlet is not None:
        if outlet <= inlet:
            raise scope_error(CALC_ID, "the water does not get warmer.", "water_outlet must be above water_inlet.")
        out["water_flow"] = 3.6 * used / (4.187 * (outlet - inlet))
    if demand is not None and demand > recoverable:
        ctx.warn("demand_above", "The building asks for more heat than the machine can give. The rest needs a boiler.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery chiller: heat that can be used and what it is worth",
        version="1.0.0",
        summary=(
            "Heat that a chiller with heat recovery can give off to hot water, from its cooling load and the "
            "power of its compressor, with the share that a desuperheater reaches, the water it can heat, the "
            "rest that still goes to the tower and the efficiency of the two together."
        ),
        keywords=(
            "heat recovery chiller",
            "desuperheater",
            "condenser heat recovery",
            "free hot water from a chiller",
            "total heat recovery",
            "combined COP",
            "热回收冷水机组",
            "冷凝热回收",
            "部分热回收",
            "过热段回收",
            "免费热水",
            "综合能效",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Cooling that the machine delivers.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eer",
                "Energy efficiency ratio of the machine when it also recovers heat.",
                symbol="EER",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "compressor_power",
                "Power that the machine takes up, if the ratio is not given.",
                unit="kW",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "recovery",
                "full: the whole condenser gives its heat to the water. desuperheat: only the superheated part is used, with the share that is given.",
                kind="choice",
                choices=("full", "desuperheat"),
                default="full",
                default_reason="a machine that recovers the whole condenser heat",
            ),
            Param(
                "desuperheat_share",
                "Share of the condenser heat that the desuperheater can take.",
                symbol="s_d",
                hard_min=0.02,
                hard_max=1.0,
                default=0.15,
                default_reason="usual share of the superheat in the heat of condensation",
            ),
            Param(
                "heat_demand",
                "Heat that the building can use at that temperature at the same time.",
                unit="kW",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "water_inlet",
                "Temperature of the water that enters the recovery.",
                unit="degC",
                symbol="t_wi",
                hard_min=5.0,
                hard_max=70.0,
                required=False,
            ),
            Param(
                "water_outlet",
                "Temperature of the water that leaves it.",
                unit="degC",
                symbol="t_wo",
                hard_min=20.0,
                hard_max=90.0,
                required=False,
            ),
            Param(
                "boiler_efficiency",
                "Efficiency of the boiler that the recovered heat replaces, for what it saves.",
                symbol="η_b",
                hard_min=0.1,
                hard_max=30.0,
                default=0.9,
                default_reason="usual yearly efficiency of a gas boiler",
            ),
        ),
        outputs=(
            Output("condenser_heat", "Heat that the condenser gives off.", "kW", "Q_c"),
            Output("recoverable", "Heat that the machine can give to the water.", "kW", "Q_r"),
            Output("used", "Heat that the building really uses.", "kW", "Q_u"),
            Output("to_tower", "Heat that still has to go to the tower or to the air.", "kW", "Q_t"),
            Output("water_flow", "Water that the recovery heats.", "m**3/h", "V_w"),
            Output("power", "Power of the machine.", "kW", "W"),
            Output("combined_cop", "Cooling and used heat together over the power.", "1", "COP_t"),
            Output("heat_cop", "Used heat over the power.", "1", "COP_h"),
            Output("fuel_saved", "Fuel that the boiler does not have to burn.", "kW", "Q_f"),
            Output("recovery_share", "Used heat over the heat of the condenser.", "1", "s_r"),
        ),
        formulas=(
            "W = Q_e/EER if the power is not given",
            "Q_c = Q_e + W",
            "Q_r = Q_c (full) or s_d·Q_c (desuperheat)",
            "Q_u = min(Q_r, Q_d)",
            "Q_t = Q_c − Q_u",
            "V_w = 3.6·Q_u/[4.187·(t_wo − t_wi)]",
            "COP_t = (Q_e + Q_u)/W, COP_h = Q_u/W",
            "Q_f = Q_u/η_b, s_r = Q_u/Q_c",
        ),
        assumptions=(
            "Steady state: cooling and the use of the heat happen at the same time.",
            "All the power of the compressor turns into heat in the condenser.",
            "Water with 4.187 kJ/(kg·K) and 1000 kg/m³.",
        ),
        limitations=(
            (
                "A machine that heats water to a high temperature has to condense at a high temperature, which lowers "
                "its efficiency. Use the ratio that holds in that mode, not the one of the catalogue at the usual "
                "condensing temperature."
            ),
            (
                "Heat that the building cannot use at the same time has to be stored or is lost. The result Q_u "
                "counts only what is used."
            ),
            (
                "The share of the desuperheater is a rough figure: it depends on the refrigerant, on the discharge "
                "temperature and on the water that is heated. Take the value of the maker where there is one."
            ),
            (
                "The fuel saved is the useful heat over the efficiency of the boiler; the electricity of the machine "
                "is not subtracted. Compare with mechanical/N-8211."
            ),
            "Standby losses of the storage and the pumps of the recovery are not counted.",
        ),
        sources=(
            own(
                "Energy balance of the condenser of a chiller",
                "The condenser gives off the cooling load and the power of the compressor; what the building can use at the same time is the recovered heat.",
            ),
        ),
        related=(
            "mechanical/N-8211",
            "mechanical/N-8205",
            "mechanical/N-9001",
        ),
        formula=_formula,
    )
)
