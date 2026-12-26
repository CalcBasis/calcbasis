"""mechanical/U-9211 — regenerative thermal oxidizer."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-9211"


def _formula(v, ctx):
    cold, hot, share = v["inlet_temperature"], v["chamber_temperature"], v["recovery"]
    if hot <= cold:
        raise scope_error(CALC_ID, "the chamber is not hotter than the waste gas.", "Check the temperatures.")
    flow = v["gas_flow"] / 3600.0
    whole = flow * v["gas_capacity"] * (hot - cold)
    released = flow * v["concentration"] * v["heating_value"]
    need = whole * (1.0 - share) + v["wall_loss"]
    out = {
        "fuel_power": max(0.0, need - released),
        "surplus": max(0.0, released - need),
        "self_sustaining": need / (flow * v["heating_value"]),
        "outlet_temperature": hot - share * (hot - cold),
        "recovered_heat": whole * share,
        "released_heat": released,
        "preheat_temperature": cold + share * (hot - cold),
    }
    store = [v[n] for n in ("switch_time", "store_capacity", "store_swing")]
    if all(x is not None for x in store):
        mass = whole * share * store[0] / (store[1] * store[2])
        out["store_mass"] = mass
        if v["store_density"] is not None:
            out["store_volume"] = mass / v["store_density"]
    elif any(x is not None for x in [*store, v["store_density"]]):
        raise missing(
            CALC_ID,
            "the ceramic needs switch_time, store_capacity and store_swing.",
            "Give all three, or none of them.",
        )
    if out["surplus"] > 0.0:
        ctx.warn("too_rich", "The gas gives more heat than the unit needs: provide a hot bypass or dilute the gas.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Regenerative thermal oxidizer: heat balance and mass of the heat store",
        version="1.0.0",
        summary=(
            "Outlet temperature, fuel, and the solvent concentration at which a regenerative thermal oxidizer "
            "runs without fuel, from its heat recovery, and the ceramic mass that stores the heat of one half "
            "cycle."
        ),
        keywords=(
            "RTO",
            "regenerative thermal oxidizer",
            "autothermal concentration",
            "ceramic heat storage",
            "VOC incineration",
            "thermal efficiency regenerator",
            "valve switching time",
            "蓄热式热氧化",
            "蓄热燃烧",
            "RTO 热效率",
            "蓄热体用量",
            "自热浓度",
            "切换时间",
            "挥发性有机物",
        ),
        inputs=(
            positive("gas_flow", "Waste gas flow at normal conditions.", "m**3/h", "q_N"),
            positive(
                "gas_capacity",
                "Heat capacity of the gas per volume at normal conditions, mean between inlet and chamber.",
                "kJ/(m**3*K)",
                "c_N",
            ),
            temperature("inlet_temperature", "Temperature of the waste gas.", "t_1"),
            temperature("chamber_temperature", "Temperature of the combustion chamber.", "t_K"),
            Param(
                "recovery",
                "Heat recovery of the regenerator: warming of the gas over the largest possible warming.",
                unit="1",
                symbol="η_R",
                hard_min=0.0,
                hard_max=0.99,
            ),
            nonnegative(
                "concentration",
                "Combustible matter in the gas, per volume at normal conditions.",
                "g/m**3",
                "c_V",
                required=False,
                default=0.0,
                default_reason="clean gas, as at the start",
            ),
            positive("heating_value", "Lower heating value of the combustible matter.", "kJ/g", "h_V"),
            nonnegative(
                "wall_loss",
                "Heat lost through the walls.",
                "kW",
                "Q_w",
                required=False,
                default=0.0,
                default_reason="left out",
            ),
            positive("switch_time", "Time between two changes of the flow direction.", "s", "θ_s", required=False),
            positive("store_capacity", "Specific heat capacity of the ceramic.", "kJ/(kg*K)", "c_C", required=False),
            positive(
                "store_swing",
                "Mean temperature swing of the ceramic during one half cycle.",
                "delta_degC",
                "Δ t_C",
                required=False,
            ),
            positive("store_density", "Mass of ceramic per bed volume.", "kg/m**3", "ρ_C", required=False),
        ),
        outputs=(
            Output("fuel_power", "Heat that the burner must give; 0 if the gas burns by itself.", "kW", "Q_F"),
            Output("surplus", "Heat to take out of the chamber, for example by a hot bypass.", "kW", "Q_S"),
            Output("self_sustaining", "Concentration from which no fuel is needed.", "g/m**3", "c_A"),
            Output("outlet_temperature", "Mean temperature of the cleaned gas.", "degC", "t_2"),
            Output("recovered_heat", "Heat that the ceramic hands over.", "kW", "Q_R"),
            Output("released_heat", "Heat of the combustible matter.", "kW", "Q_V"),
            Output("preheat_temperature", "Temperature of the gas when it enters the chamber.", "degC", "t_P"),
            Output("store_mass", "Mass of the ceramic of one bed.", "kg", "m_C"),
            Output("store_volume", "Volume of the ceramic of one bed.", "m**3", "V_C"),
        ),
        formulas=(
            "Q_R = q_N·c_N·η_R·(t_K − t_1), t_P = t_1 + η_R·(t_K − t_1)",
            "Q_F − Q_S = q_N·c_N·(1 − η_R)·(t_K − t_1) + Q_w − Q_V, Q_V = q_N·c_V·h_V",
            "c_A = [c_N·(1 − η_R)·(t_K − t_1) + Q_w/q_N]/h_V, t_2 = t_K − η_R·(t_K − t_1)",
            "m_C = Q_R·θ_s/(c_C·Δt_C), V_C = m_C/ρ_C",
        ),
        assumptions=(
            (
                "The same heat capacity flow in both directions: the combustion air and the gas of the burner are "
                "neglected."
            ),
            "Complete combustion in the chamber. Steady cycles.",
        ),
        limitations=(
            (
                "The heat recovery is an input: it depends on the height and the surface of the ceramic and on the "
                "switch time."
            ),
            (
                "Keep the concentration well below the lower explosion limit; the limit itself must be checked apart "
                "from this."
            ),
            ("The rules of a country, such as HJ 1093 in China, set demands of their own that are not checked here."),
        ),
        sources=(
            own(
                "Heat balance of a regenerator with a combustion chamber",
                "Heat in and out of the chamber and of one ceramic bed; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-9207",
            "mechanical/U-9208",
            "mechanical/U-9209",
        ),
        formula=_formula,
    )
)
