"""mechanical/U-1212 — carbon activity of a gas."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import ZERO, fraction, missing, own, positive, scope_error, temperature
from ._solids import solid_gibbs
from ._thermo import NASA, NASA_R, gibbs

CALC_ID = "mechanical/U-1212"


def _formula(v, ctx):
    t = v["temperature"] + ZERO
    if not 298.0 <= t <= 3000.0:
        raise scope_error(CALC_ID, "the temperature must lie between 25 °C and 2726 °C.", "Check temperature.")
    names = ("carbon_monoxide", "carbon_dioxide", "hydrogen", "steam", "methane")
    if sum(v[n] for n in names) > 1.0 + 1e-9:
        raise CalcError("invalid_value", f"{CALC_ID}: the mole fractions add up to more than 1.", hint="Check them.")
    co, co2, h2, steam, methane = (v[n] * v["pressure"] for n in names)
    carbon = solid_gibbs("graphite", t)
    g = {n: gibbs(n, t) for n in ("CO", "CO2", "H2", "H2O", "CH4")}
    k1, k2, k3 = (
        math.exp(-d / (NASA_R * t))
        for d in (
            carbon + g["CO2"] - 2.0 * g["CO"],
            carbon + g["H2O"] - g["CO"] - g["H2"],
            carbon + 2.0 * g["H2"] - g["CH4"],
        )
    )
    found = {}
    if co > 0.0 and co2 > 0.0:
        found["activity_boudouard"] = k1 * co**2 / co2
    if co > 0.0 and h2 > 0.0 and steam > 0.0:
        found["activity_reduction"] = k2 * co * h2 / steam
    if methane > 0.0 and h2 > 0.0:
        found["activity_cracking"] = k3 * methane / h2**2
    if not found:
        raise missing(CALC_ID, "no reaction has all its gases.", "Give CO and CO2, or CO, H2 and steam, or CH4 and H2.")
    top = max(found.values())
    if top > 1.0:
        ctx.warn("carbon_possible", "The carbon activity is above 1: carbon can form.")
    return {
        **found,
        "constant_boudouard": k1,
        "constant_reduction": k2,
        "constant_cracking": k3,
        "highest_activity": top,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Carbon formation from a gas: carbon activity",
        version="1.0.0",
        summary=(
            "Tells whether a gas with carbon monoxide, carbon dioxide, hydrogen, steam and methane can form "
            "carbon, from the carbon activity of three reactions with graphite, for reformers, shift reactors and "
            "gas heaters."
        ),
        keywords=(
            "carbon activity",
            "carbon formation",
            "coking tendency thermodynamic",
            "Boudouard reaction",
            "metal dusting",
            "methane cracking",
            "steam reforming carbon limit",
            "析碳",
            "碳活度",
            "积碳",
            "歧化反应",
            "甲烷裂解",
            "金属粉化",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Absolute pressure.", "bar", "p"),
            *(
                fraction(
                    name, f"Mole fraction of {text}.", symbol, required=False, default=0.0, default_reason="not there"
                )
                for name, text, symbol in (
                    ("carbon_monoxide", "CO", "y_1"),
                    ("carbon_dioxide", "CO2", "y_2"),
                    ("hydrogen", "H2", "y_3"),
                    ("steam", "steam", "y_4"),
                    ("methane", "CH4", "y_5"),
                )
            ),
        ),
        outputs=(
            Output("activity_boudouard", "Carbon activity by 2 CO = C + CO2.", "1", "a_1"),
            Output("activity_reduction", "Carbon activity by CO + H2 = C + H2O.", "1", "a_2"),
            Output("activity_cracking", "Carbon activity by CH4 = C + 2 H2.", "1", "a_3"),
            Output("constant_boudouard", "Equilibrium constant of 2 CO = C + CO2, in 1/bar.", "1", "K_1"),
            Output("constant_reduction", "Equilibrium constant of CO + H2 = C + H2O, in 1/bar.", "1", "K_2"),
            Output("constant_cracking", "Equilibrium constant of CH4 = C + 2 H2, in bar.", "1", "K_3"),
            Output("highest_activity", "Highest of the carbon activities.", "1", "a_h"),
        ),
        formulas=(
            "a_1 = K_1·p_CO²/p_CO2, a_2 = K_2·p_CO·p_H2/p_H2O, a_3 = K_3·p_CH4/p_H2²",
            "p_i = y_i·p in bar, ln K = −ΔG/(R·T) from the NASA polynomials of the gases and of graphite",
        ),
        assumptions=(
            "Ideal gas. The carbon is graphite with an activity of 1.",
            "Above 1 carbon can form by the reaction, below 1 the gas takes carbon up.",
        ),
        limitations=(
            (
                "Carbon on nickel grows as whiskers whose activity differs from graphite: limits from tests with the "
                "catalyst come first."
            ),
            "The rate is not covered: methane cracks only above some 600 °C or on a catalyst.",
            (
                "If the three activities differ, the gas is not in equilibrium with itself. Near a catalyst use the "
                "gas after the shift reaction."
            ),
        ),
        sources=(
            NASA,
            own("Carbon activity", "Equilibrium constant of each reaction over the quotient of the pressures."),
        ),
        related=(
            "mechanical/U-1207",
            "mechanical/U-1203",
            "mechanical/U-1201",
        ),
        formula=_formula,
    )
)
