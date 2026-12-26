"""mechanical/X-6306 — vacuum deaeration of water."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error
from ._degas import release
from ._water import VAPOR_PRESSURE, vapor_pressure

CALC_ID = "mechanical/X-6306"


DEGASSING = own(
    "Equilibrium of two dissolved gases under vacuum",
    "Henry law and balance of each gas in every stage; the partial pressures and the steam add up to the pressure.",
)
MASSES = 31.998, 28.014


def _formula(v, ctx):
    t, flow = v["temperature"], v["water_flow"]
    if not 0.0 <= t <= 100.0:
        raise scope_error(CALC_ID, "the water must be between 0 and 100 °C.", "Check the temperature.")
    steam = vapor_pressure(t)
    solubility = v["oxygen_constant"], v["nitrogen_constant"]
    amounts = [c * flow / mass for c, mass in zip((v["oxygen"], v["nitrogen"]), MASSES, strict=True)]
    out, last = {"water_vapor_pressure": steam}, math.inf
    for j, stage in enumerate(v["stages"], 1):
        p = stage["pressure"]
        if p >= last:
            raise value_error(CALC_ID, "the pressures must fall from stage to stage.", "Sort the table.")
        dry, last = p - steam, p
        if dry <= 1e-4 * steam:
            raise scope_error(CALC_ID, f"the water boils at the pressure of stage {j}.", "Raise the pressure.")
        free = release(amounts, [h * flow * dry * 1000.0 for h in solubility])
        amounts = [n - g for n, g in zip(amounts, free, strict=True)]
        gas = sum(free)
        out[f"oxygen_{j}"] = amounts[0] * MASSES[0] / flow
        out[f"suction_{j}"] = gas * R_GAS * (t + ZERO) / (dry * 1000.0)
        dry_mass = sum(g * mass for g, mass in zip(free, MASSES, strict=True))
        out[f"suction_mass_{j}"] = (dry_mass + 18.015 * gas * steam / dry) / 1000.0
        if gas == 0.0:
            ctx.warn("no_gas", "In one stage no gas comes out: its pressure is too high.")
    out["oxygen_left"] = amounts[0] * MASSES[0] / flow
    out["nitrogen_left"] = amounts[1] * MASSES[1] / flow
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum deaerator: oxygen left and load of the vacuum pump",
        version="1.0.0",
        summary=(
            "Oxygen and nitrogen left in water after one to three vacuum stages in equilibrium, and the gas and "
            "steam that each vacuum pump must take."
        ),
        keywords=(
            "vacuum deaeration water",
            "oxygen removal vacuum tower",
            "vacuum degasser seawater injection",
            "deaerator vacuum pump load",
            "真空脱氧",
            "真空脱气塔",
            "水 脱氧 真空度",
            "脱氧塔 抽气量",
            "除氧 真空泵",
        ),
        inputs=(
            positive("water_flow", "Water.", "m**3/h", "Q_W"),
            temperature("temperature", "Temperature of the water.", "t"),
            positive("oxygen", "Dissolved oxygen at the inlet.", "mg/L", "c_O", hard_max=1000.0),
            positive("nitrogen", "Dissolved nitrogen at the inlet.", "mg/L", "c_N", hard_max=1000.0),
            positive(
                "oxygen_constant",
                "Henry constant of oxygen at this temperature, amount in the water over partial pressure.",
                "mol/(m**3*Pa)",
                "H_O",
            ),
            positive("nitrogen_constant", "Henry constant of nitrogen at this temperature.", "mol/(m**3*Pa)", "H_N"),
            Param(
                "stages",
                "Absolute pressures of the stages, falling.",
                kind="table",
                min_rows=1,
                max_rows=3,
                fields=(positive("pressure", "Absolute pressure of the stage.", "kPa", "p_j"),),
            ),
        ),
        outputs=(
            Output("water_vapor_pressure", "Vapour pressure of the water.", "kPa", "p_w"),
            Output("oxygen_left", "Oxygen left after the last stage.", "mg/L", "c_E"),
            Output("nitrogen_left", "Nitrogen left after the last stage.", "mg/L", "c_R"),
            Output("oxygen_1", "Oxygen left after stage 1.", "mg/L", "c_1"),
            Output("oxygen_2", "Oxygen left after stage 2.", "mg/L", "c_2"),
            Output("oxygen_3", "Oxygen left after stage 3.", "mg/L", "c_3"),
            Output(
                "suction_1",
                "Gas with steam that the pump of stage 1 takes, at the state of the stage.",
                "m**3/h",
                "Q_1",
            ),
            Output(
                "suction_2",
                "Gas with steam that the pump of stage 2 takes, at the state of the stage.",
                "m**3/h",
                "Q_2",
            ),
            Output(
                "suction_3",
                "Gas with steam that the pump of stage 3 takes, at the state of the stage.",
                "m**3/h",
                "Q_3",
            ),
            Output("suction_mass_1", "The same by mass.", "kg/h", "m_1"),
            Output("suction_mass_2", "The same by mass.", "kg/h", "m_2"),
            Output("suction_mass_3", "The same by mass.", "kg/h", "m_3"),
        ),
        formulas=(
            "p_w: vapour pressure of water at t",
            "n_i: moles of oxygen (31.998) and nitrogen (28.014) in the water",
            "stage: Σ n_i/[G + H_i·Q_W·(p_j − p_w)] = 1",
            "g_i = n_i·G/[G + H_i·Q_W·(p_j − p_w)], left: n_i − g_i",
            "Q_j = G·R·T/(p_j − p_w)",
            "m_j = Σ g_i·M_i + 18.015·G·p_w/(p_j − p_w)",
        ),
        assumptions=(
            "Water and gas leave each stage in equilibrium, and the gas is saturated with steam.",
            "Oxygen and nitrogen are the only gases; carbon dioxide and air leaks are left out.",
        ),
        limitations=(
            "A real packing stays above the equilibrium: a few stages in series or a taller bed make up for it.",
            "Add the air that leaks in; at low pressure it is often the larger part.",
            "The nearer the pressure is to the vapour pressure, the more steam the pump takes.",
        ),
        sources=(
            DEGASSING,
            VAPOR_PRESSURE,
        ),
        related=(
            "mechanical/S-7006",
            "mechanical/X-1502",
            "mechanical/X-6307",
            "mechanical/X-7004",
        ),
        formula=_formula,
    )
)
