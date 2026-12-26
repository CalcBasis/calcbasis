"""mechanical/N-8402 — volume of water storage."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_158, scope_error

CALC_ID = "mechanical/N-8402"


def _formula(v, ctx):
    volume = 3600.0 * v["energy"] / (v["performance"] * v["density"] * v["specific_heat"] * v["temperature_difference"])
    out = {
        "volume": volume,
        "unit_storage": v["energy"] / volume,
        "ideal_volume": v["performance"] * volume,
    }
    if v["water_depth"] is not None:
        diameter = math.sqrt(4.0 * volume / (math.pi * v["water_depth"]))
        out["diameter"] = diameter
        out["slenderness"] = v["water_depth"] / diameter
        if v["water_depth"] > 60.0:
            raise scope_error(CALC_ID, "the tank would be deeper than 60 m.", "Check water_depth.")
    if v["charging_hours"] is not None:
        out["charging_capacity"] = v["energy"] / (v["performance"] * v["charging_hours"])
        out["charging_flow"] = volume / v["charging_hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chilled or hot water storage: volume of the tank (JGJ 158-2018)",
        version="1.0.0",
        summary=(
            "Useful volume of a tank that stores chilled or hot water for a given amount of energy after JGJ "
            "158-2018, with the size of a round tank and the capacity of the machine that fills it."
        ),
        keywords=(
            "chilled water storage tank",
            "hot water storage tank",
            "thermal energy storage volume",
            "stratified tank",
            "figure of merit",
            "水蓄冷",
            "水蓄热",
            "蓄冷水槽容积",
            "蓄热水箱",
            "分层水槽",
            "完善度",
        ),
        inputs=(
            Param(
                "energy",
                "Energy that the tank must give in one cycle.",
                unit="kWh",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_difference",
                "Temperature difference between supply and return water of the tank.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "performance",
                "Energy that the tank gives over the energy that its water could give.",
                symbol="K",
                hard_min=0.3,
                hard_max=1.0,
                soft_min=0.85,
                soft_max=0.90,
                range_reason="clause 3.3.11 of JGJ 158-2018 gives 0.85 to 0.90",
                default=0.85,
                default_reason="lower value of clause 3.3.11 of JGJ 158-2018",
            ),
            Param(
                "density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=900.0,
                hard_max=1100.0,
                default=1000.0,
                default_reason="cold water; about 972 at 80 °C",
            ),
            Param(
                "specific_heat",
                "Specific heat of the water.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=3.5,
                hard_max=4.5,
                default=4.187,
                default_reason="water",
            ),
            Param(
                "water_depth",
                "Depth of the water in a round tank.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "charging_hours",
                "Hours in which the tank is filled with energy.",
                unit="h",
                symbol="n_1",
                hard_min=0.5,
                hard_max=24.0,
                required=False,
            ),
        ),
        outputs=(
            Output("volume", "Useful volume of the tank.", "m**3", "L"),
            Output("unit_storage", "Energy per volume.", "kWh/m**3", "q_L"),
            Output("ideal_volume", "Volume without any loss by mixing and heat gain.", "m**3", "L_0"),
            Output("diameter", "Inner diameter of the round tank.", "m", "D"),
            Output("slenderness", "Depth over diameter.", "1", "r_H"),
            Output("charging_capacity", "Mean capacity to fill the tank.", "kW", "q_1"),
            Output("charging_flow", "Mean water flow to fill the tank.", "m**3/h", "G_1"),
        ),
        formulas=(
            "L = 3600·Q/(K·ρ·c·Δt)",
            "L_0 = K·L",
            "q_L = Q/L",
            "D = √(4·L/(π·H))",
            "r_H = H/D",
            "q_1 = Q/(K·n_1)",
            "G_1 = L/n_1",
        ),
        assumptions=(
            "The tank is emptied and filled once per cycle.",
            "The energy that the tank does not give back counts for the machine that fills it.",
        ),
        limitations=(
            "The volume is that of the water that takes part. Add the space above and below the diffusers.",
            (
                "The standard asks for a Froude number below 2 and a Reynolds number of 240 to 850 at the diffusers. "
                "They are not checked here."
            ),
            "A tall tank mixes less. Water above 100 °C or under pressure is a pressure vessel.",
        ),
        sources=(JGJ_158,),
        related=(
            "mechanical/N-8401",
            "mechanical/N-7204",
            "mechanical/N-7101",
        ),
        formula=_formula,
    )
)
