"""mechanical/X-6108 — oxidation air of a scrubber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, fraction, own, positive, temperature

CALC_ID = "mechanical/X-6108"


OXIDATION = own(
    "Balance of oxygen for sulfite",
    "Half a mole of oxygen for each mole of sulfur dioxide; static pressure of the slurry.",
)


def _formula(v, ctx):
    n = v["sulfur_dioxide"] / 64.06
    oxygen = 16.0 * n * (1.0 - v["natural_oxidation"])
    air = oxygen / (0.2314 * v["oxygen_utilization"])
    out = {"oxygen": oxygen, "air": air, "air_volume": air / 28.96 * 22.414, "oxygen_ratio": air * 0.2314 / 16.0 / n}
    low = high = v["ambient_pressure"]
    if v["submergence"] is not None:
        high = low + v["slurry_density"] * 9.80665 * v["submergence"] / 1000.0
        out["sparger_pressure"] = high
    if v["tank_diameter"] is not None:
        volume = air / 28.96 * R_GAS * (v["tank_temperature"] + ZERO) / (0.5 * (low + high)) / 3600.0
        out["gas_velocity"] = volume / (math.pi * v["tank_diameter"] ** 2 / 4.0)
        if out["gas_velocity"] > 0.1:
            ctx.warn("fast_gas", "More than 0.1 m/s in the empty tank: large bubbles, foam and a level that rises.")
    if v["natural_oxidation"] >= 1.0:
        ctx.warn("no_air", "The flue gas oxidizes everything: no air is needed.")
    if v["oxygen_utilization"] > 0.6:
        ctx.warn("high_utilization", "More than 60 % of the oxygen used is rare; check this value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oxidation air for sulfite in a wet scrubber",
        version="1.0.0",
        summary=(
            "Oxygen and air to turn the sulfite of a wet flue gas scrubber into sulfate, with the pressure at the "
            "spargers and the gas velocity in the tank."
        ),
        keywords=(
            "oxidation air flue gas desulfurization",
            "forced oxidation air",
            "sulfite to sulfate oxygen",
            "oxidation blower capacity",
            "gypsum oxidation air",
            "氧化空气量",
            "氧化风机 风量",
            "亚硫酸钙 氧化",
            "强制氧化 空气",
            "脱硫 氧化风",
        ),
        inputs=(
            positive("sulfur_dioxide", "Sulfur dioxide taken up by the liquid.", "kg/h", "m_A"),
            fraction(
                "natural_oxidation",
                "Share that the oxygen of the flue gas oxidizes in the tower.",
                "f_N",
                default=0.0,
                default_reason="all of the oxygen from the blower",
            ),
            Param(
                "oxygen_utilization",
                "Share of the oxygen in the blown air that is used.",
                symbol="η_O",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("submergence", "Depth of the spargers below the level.", "m", "h_s", required=False),
            positive(
                "slurry_density",
                "Density of the slurry.",
                "kg/m**3",
                "ρ_s",
                default=1100.0,
                default_reason="gypsum slurry with some 15 % of solids",
            ),
            positive("tank_diameter", "Diameter of the tank.", "m", "D_T", required=False),
            temperature(
                "tank_temperature",
                "Temperature of the slurry.",
                "t",
                default=50.0,
                default_reason="usual for a wet scrubber",
            ),
            positive(
                "ambient_pressure",
                "Pressure above the slurry.",
                "kPa",
                "P_0",
                default=101.325,
                default_reason="atmospheric pressure",
            ),
        ),
        outputs=(
            Output("oxygen", "Oxygen that reacts from the blown air.", "kg/h", "m_O"),
            Output("air", "Dry air to be blown in.", "kg/h", "m_L"),
            Output("air_volume", "Dry air at 0 °C and 101.325 kPa.", "m**3/h", "V_n"),
            Output("oxygen_ratio", "Oxygen atoms blown in over sulfur dioxide, in moles.", "1", "r_O"),
            Output("sparger_pressure", "Pressure at the spargers without the losses of the pipes.", "kPa", "P_s"),
            Output("gas_velocity", "Velocity of the air in the empty tank, at half depth.", "m/s", "u_G"),
        ),
        formulas=(
            "SO3^2− + 0.5·O2 → SO4^2−",
            "n = m_A/64.06, m_O = 0.5·32.00·n·(1 − f_N)",
            "m_L = m_O/(0.2314·η_O)",
            "V_n = m_L/28.96·22.414",
            "r_O = 2·m_L·0.2314/32.00/n",
            "P_s = P_0 + ρ_s·g·h_s",
            "u_G = 4·m_L·R·T/(28.96·P_m·π·D_T^2), P_m = (P_0 + P_s)/2",
        ),
        assumptions=(
            "All of the sulfur dioxide becomes sulfate in the end.",
            "Dry air with 23.14 % oxygen by mass; the water vapour that the air takes up is not counted.",
        ),
        limitations=(
            (
                "The utilization depends on depth, bubble size and stirring. Take it from the maker or from a test; "
                "it is far below 1."
            ),
            "The blower also has to overcome pipes, valves and spargers.",
            (
                "The reaction needs a low pH and dissolved metals as catalyst; this balance does not say how fast it "
                "runs."
            ),
        ),
        sources=(OXIDATION,),
        related=(
            "mechanical/X-6103",
            "mechanical/X-6106",
            "mechanical/X-6109",
            "mechanical/S-5008",
        ),
        formula=_formula,
    )
)
