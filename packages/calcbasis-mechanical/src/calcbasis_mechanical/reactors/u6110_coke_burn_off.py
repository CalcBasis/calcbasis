"""mechanical/U-6110 — air and temperature of a coke burn-off."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, bisect, own, positive, scope_error, temperature
from ._thermo import HIGH, NASA, check_temperature, enthalpy

CALC_ID = "mechanical/U-6110"


CARBON, HYDROGEN = 12.0107, 2.01588  # g/mol


def _formula(v, ctx):
    coke = v["catalyst_mass"] * v["coke_share"]
    carbon, hydrogen = (1.0 - v["hydrogen_share"]) * coke / CARBON, v["hydrogen_share"] * coke / HYDROGEN
    monoxide = v["monoxide_share"] * carbon
    products = {"CO2": carbon - monoxide, "CO": monoxide, "H2O": hydrogen}
    oxygen = products["CO2"] + monoxide / 2.0 + hydrogen / 2.0
    heat = -sum(n * enthalpy(name, 298.15) for name, n in products.items()) / 1000.0
    start = v["gas_temperature"] + ZERO
    check_temperature(CALC_ID, start)

    def surplus(share, t):
        """Heat content behind less in front, in MJ, at the oxygen share and the outlet temperature."""
        fed = oxygen / v["oxygen_use"]
        inert = fed * (1.0 - share) / share
        gain = inert * (enthalpy("N2", t) - enthalpy("N2", start))
        gain += (fed - oxygen) * enthalpy("O2", t) - fed * enthalpy("O2", start)
        return (gain + sum(n * enthalpy(name, t) for name, n in products.items())) / 1000.0

    share = v["oxygen_share"]
    gas = oxygen / v["oxygen_use"] / share * GAS_CONSTANT * ZERO / 101.325
    out = {
        "coke_mass": coke,
        "oxygen_needed": oxygen,
        "gas_needed": gas,
        "heat": heat,
        "heat_per_coke": heat / coke,
    }
    if v["gas_flow"] is not None:
        out["time"] = gas / v["gas_flow"]
    if surplus(share, HIGH) >= 0.0:
        out["gas_outlet"] = bisect(lambda t: surplus(share, t), start, HIGH) - ZERO
    else:
        ctx.warn("very_hot", "The balance leaves the range of the gas data: the oxygen content is far too high.")
    top = v["allowed_temperature"]
    if top is not None:
        if top <= v["gas_temperature"]:
            raise scope_error(CALC_ID, "the allowed temperature is not above that of the gas.", "Check both.")
        check_temperature(CALC_ID, top + ZERO)
        if out.get("gas_outlet", math.inf) > top:
            ctx.warn("too_hot", "The gas gets hotter than allowed: lower the oxygen content.")
        if surplus(1.0, top + ZERO) >= 0.0:
            out["oxygen_allowed"] = 1.0
        else:
            out["oxygen_allowed"] = bisect(lambda y: -surplus(y, top + ZERO), 1e-9, 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Burning coke off a catalyst: air, time and temperature",
        version="1.0.0",
        summary=(
            "Oxygen and gas needed to burn the coke off a catalyst, the time at a given gas flow, the heat "
            "released and the temperature of the gas behind the burning zone from the oxygen content of the gas."
        ),
        keywords=(
            "coke burn-off",
            "catalyst regeneration",
            "regeneration air",
            "burn off oxygen content",
            "coke combustion temperature",
            "decoking",
            "催化剂再生",
            "烧焦",
            "烧炭",
            "再生空气量",
            "再生温升",
            "结焦",
        ),
        inputs=(
            positive("catalyst_mass", "Mass of the catalyst.", "kg", "m_c"),
            Param(
                "coke_share",
                "Coke over mass of the catalyst.",
                unit="1",
                symbol="w_K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hydrogen_share",
                "Mass share of hydrogen in the coke; the rest counts as carbon.",
                unit="1",
                symbol="w_H",
                hard_min=0.0,
                hard_max=0.25,
            ),
            Param(
                "monoxide_share",
                "Share of the carbon that burns to carbon monoxide.",
                unit="1",
                symbol="s_CO",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=0.0,
                default_reason="complete burning, the most heat",
            ),
            Param(
                "oxygen_share",
                "Mole fraction of oxygen in the gas, the rest nitrogen.",
                unit="1",
                symbol="y_O2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "oxygen_use",
                "Share of the oxygen that is used up.",
                unit="1",
                symbol="x_O",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="sharp burning zone",
            ),
            temperature("gas_temperature", "Temperature of the gas at the inlet.", "t_g"),
            positive("gas_flow", "Flow of the gas at 0 °C and 1 atm, for the time.", "m**3/h", "q_g", required=False),
            temperature(
                "allowed_temperature",
                "Highest temperature that the catalyst stands, for the oxygen content allowed.",
                "t_z",
                required=False,
            ),
        ),
        outputs=(
            Output("coke_mass", "Mass of the coke.", "kg", "m_K"),
            Output("oxygen_needed", "Oxygen that burns the coke.", "kmol", "n_O"),
            Output("gas_needed", "Gas needed at 0 °C and 1 atm.", "m**3", "V_g"),
            Output("time", "Time of the burn-off.", "h", "θ"),
            Output("heat", "Heat released, water as vapour.", "MJ", "Q"),
            Output("heat_per_coke", "Heat per mass of coke.", "MJ/kg", "q_K"),
            Output("gas_outlet", "Temperature of the gas that takes up all the heat.", "degC", "t_o"),
            Output("oxygen_allowed", "Highest mole fraction of oxygen for the allowed temperature.", "1", "y_z"),
        ),
        formulas=(
            "n_C = (1 − w_H)·m_K/M_C, n_H2 = w_H·m_K/M_H2, n_O = n_C·(1 − s_CO/2) + n_H2/2",
            "V_g = 22.414·n_O/(y_O2·x_O), θ = V_g/q_g",
            "Q = −Σν_i·H_i at 25 °C for CO2, CO and H2O as vapour, q_K = Q/m_K",
            "Σn_i·H_i(t_o) of the gas behind = Σn_i·H_i(t_g) of the gas in front",
        ),
        assumptions=(
            (
                "The coke behaves like a mixture of carbon and hydrogen; its own heat of formation and its warmth are "
                "neglected."
            ),
            (
                "All the heat goes into the gas: steady state after the bed has warmed up. Ideal gases with "
                "properties after NASA."
            ),
        ),
        limitations=(
            (
                "In a fixed bed the burning zone moves; heat stored in the bed ahead of it can make the zone hotter "
                "than this balance says."
            ),
            "Steam or carbon dioxide in the gas instead of nitrogen take up more heat.",
            "Carbon monoxide that burns behind the bed heats the outlet.",
        ),
        sources=(
            NASA,
            own(
                "Oxygen and heat balance",
                "Stoichiometry of the burning of carbon and hydrogen, with the enthalpies of the gases.",
            ),
        ),
        related=(
            "mechanical/U-2202",
            "mechanical/U-1105",
            "mechanical/U-6101",
        ),
        formula=_formula,
    )
)
