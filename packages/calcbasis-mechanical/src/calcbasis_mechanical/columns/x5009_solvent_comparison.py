"""mechanical/X-5009 — comparison of solvents for an absorber."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._absorber import ratio
from ._common import inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5009"


COMPARE = own(
    "Balances of absorber and regeneration for each solvent",
    "Least solvent from the equilibrium at the bottom of the tower, loss from a saturated gas, heat from the warming and the heat of absorption.",
)


def _formula(v, ctx):
    y1, y2, pressure = v["gas_in"], v["gas_out"], v["pressure"]
    if y2 >= y1:
        raise value_error(CALC_ID, "the gas must leave cleaner than it enters.", "Exchange gas_in and gas_out.")
    if v["excess"] <= 1.0:
        raise value_error(CALC_ID, "the solvent must be more than the least amount.", "Take an excess above 1.")
    carrier = v["gas_flow"] * (1.0 - y1)
    moles = carrier * (ratio(y1) - ratio(y2))
    out, volumes, losses, heats = {}, [], [], []
    for i, row in enumerate(v["solvents"], 1):
        rich = y1 / row["slope"]
        if rich >= 1.0:
            raise scope_error(
                CALC_ID,
                f"solvent {i} would take up more than its own amount: m is below y_1.",
                "The substance condenses; a straight equilibrium line does not hold.",
            )
        if row["vapor_pressure"] >= pressure:
            raise scope_error(
                CALC_ID, f"solvent {i} boils at the pressure of the absorber.", "Check its vapour pressure."
            )
        mass = v["excess"] * moles / ratio(rich) * row["molar_mass"]
        loss = (
            row["molar_mass"] * carrier * (1.0 + ratio(y2)) * row["vapor_pressure"] / (pressure - row["vapor_pressure"])
        )
        heat = (mass * row["heat_capacity"] * row["warming"] + moles * row["heat_of_absorption"] * 1000.0) / 3600.0
        out[f"mass_flow_{i}"], out[f"volume_flow_{i}"] = mass, mass / row["density"]
        out[f"loss_{i}"], out[f"heat_{i}"] = loss, heat
        volumes.append(mass / row["density"])
        losses.append(loss)
        heats.append(heat)
        if loss > 0.01 * mass:
            ctx.warn(
                "volatile", f"Solvent {i} loses more than 1 % of its circulation with the gas: wash or cool the gas."
            )
        if rich > 0.2:
            ctx.warn(
                "loaded",
                f"Solvent {i} would hold more than 20 mol-% of the substance: check the straight equilibrium line.",
            )
    for name, values in (("least_volume", volumes), ("least_loss", losses), ("least_heat", heats)):
        out[name] = 1 + values.index(min(values))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solvents for an absorber compared: circulation, losses and heat to regenerate",
        version="1.0.0",
        summary=(
            "Up to five solvents side by side for the same gas: circulation by mass and volume, solvent lost with "
            "the clean gas and heat for the regeneration."
        ),
        keywords=(
            "solvent selection absorption",
            "compare absorption solvents",
            "solvent circulation comparison",
            "solvent loss vapor pressure",
            "choice of absorbent",
            "吸收剂选择",
            "溶剂比较 吸收",
            "吸收剂 循环量 比较",
            "溶剂损失 再生能耗",
            "吸收溶剂 对比",
        ),
        inputs=(
            positive("gas_flow", "Flow of the entering gas.", "kmol/h", "G"),
            inner_fraction("gas_in", "Mole fraction of the substance in the entering gas.", "y_1"),
            inner_fraction("gas_out", "Mole fraction of the substance in the clean gas.", "y_2"),
            positive("pressure", "Pressure of the absorber.", "kPa", "P"),
            positive(
                "excess",
                "Solvent over the least amount, above 1.",
                "1",
                "f_L",
                default=1.4,
                default_reason="a value to start with",
                hard_max=100.0,
            ),
            Param(
                "solvents",
                "The solvents; the order numbers them.",
                kind="table",
                min_rows=1,
                max_rows=5,
                fields=(
                    positive("slope", "Slope of the equilibrium line y = m·x.", "1", "m_i", hard_max=1e6),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                    positive("density", "Density.", "kg/m**3", "ρ_i"),
                    Param(
                        "vapor_pressure",
                        "Vapour pressure at the top of the absorber.",
                        unit="kPa",
                        symbol="p_i",
                        hard_min=0.0,
                    ),
                    positive("heat_capacity", "Specific heat capacity.", "kJ/(kg*K)", "c_i"),
                    Param(
                        "warming",
                        "Temperature that the regeneration still has to add after the heat exchanger.",
                        unit="K",
                        symbol="ΔT_i",
                        hard_min=0.0,
                        hard_max=500.0,
                    ),
                    Param(
                        "heat_of_absorption",
                        "Heat to drive out the substance.",
                        unit="kJ/mol",
                        symbol="H_i",
                        default=0.0,
                        default_reason="physical solvent with little heat",
                        hard_min=0.0,
                        hard_max=500.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("mass_flow_1", "Circulation of solvent 1.", "kg/h", "L_1"),
            Output("mass_flow_2", "Circulation of solvent 2.", "kg/h", "L_2"),
            Output("mass_flow_3", "Circulation of solvent 3.", "kg/h", "L_3"),
            Output("mass_flow_4", "Circulation of solvent 4.", "kg/h", "L_4"),
            Output("mass_flow_5", "Circulation of solvent 5.", "kg/h", "L_5"),
            Output("volume_flow_1", "Volume circulated of solvent 1.", "m**3/h", "V_1"),
            Output("volume_flow_2", "Volume circulated of solvent 2.", "m**3/h", "V_2"),
            Output("volume_flow_3", "Volume circulated of solvent 3.", "m**3/h", "V_3"),
            Output("volume_flow_4", "Volume circulated of solvent 4.", "m**3/h", "V_4"),
            Output("volume_flow_5", "Volume circulated of solvent 5.", "m**3/h", "V_5"),
            Output("loss_1", "Loss with the clean gas of solvent 1.", "kg/h", "S_1"),
            Output("loss_2", "Loss with the clean gas of solvent 2.", "kg/h", "S_2"),
            Output("loss_3", "Loss with the clean gas of solvent 3.", "kg/h", "S_3"),
            Output("loss_4", "Loss with the clean gas of solvent 4.", "kg/h", "S_4"),
            Output("loss_5", "Loss with the clean gas of solvent 5.", "kg/h", "S_5"),
            Output("heat_1", "Heat for the regeneration of solvent 1.", "kW", "Q_1"),
            Output("heat_2", "Heat for the regeneration of solvent 2.", "kW", "Q_2"),
            Output("heat_3", "Heat for the regeneration of solvent 3.", "kW", "Q_3"),
            Output("heat_4", "Heat for the regeneration of solvent 4.", "kW", "Q_4"),
            Output("heat_5", "Heat for the regeneration of solvent 5.", "kW", "Q_5"),
            Output("least_volume", "Number of the solvent with the smallest volume.", "1", "i_V"),
            Output("least_loss", "Number of the solvent with the smallest loss.", "1", "i_S"),
            Output("least_heat", "Number of the solvent with the smallest heat.", "1", "i_Q"),
        ),
        formulas=(
            "Y = y/(1 − y), G_C = G·(1 − y_1), n = G_C·(Y_1 − Y_2)",
            "x_m = y_1/m_i, X_m = x_m/(1 − x_m)",
            "L_i = f_L·n·M_i/X_m, V_i = L_i/ρ_i",
            "S_i = M_i·(G_C + G_C·Y_2)·p_i/(P − p_i)",
            "Q_i = L_i·c_i·ΔT_i + n·H_i",
            "i_V, i_S, i_Q: smallest V_i, S_i, Q_i",
        ),
        assumptions=(
            "Fresh solvent without the substance, straight equilibrium line, constant temperature.",
            "The clean gas leaves saturated with solvent.",
            "Heat for stripping steam or reflux of the stripper is not counted.",
        ),
        limitations=(
            (
                "The smallest number is not yet the best solvent: price, corrosion, viscosity, toxicity and stability "
                "count too."
            ),
            "Losses by droplets and by decomposition come on top of the loss as vapour, see mechanical/X-5010.",
            "For chemical solvents take the loading from the maker, not a straight line.",
        ),
        sources=(COMPARE,),
        related=(
            "mechanical/X-5007",
            "mechanical/X-5010",
            "mechanical/X-5001",
            "mechanical/X-6009",
        ),
        formula=_formula,
    )
)
