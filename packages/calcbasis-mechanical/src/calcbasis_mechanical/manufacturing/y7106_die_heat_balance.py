"""mechanical/Y-7106 — heat balance and cycle time of a die casting die."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_BALANCE, scope_error

CALC_ID = "mechanical/Y-7106"


def _formula(v, ctx):
    if v["pouring_temperature"] <= v["ejection_temperature"]:
        raise scope_error(CALC_ID, "the metal is not hotter than the ejected part.", "Check the temperatures.")
    if v["wall_temperature"] <= v["coolant_temperature"]:
        raise scope_error(CALC_ID, "the channel wall is not hotter than the coolant.", "Check the temperatures.")
    drop = v["pouring_temperature"] - v["ejection_temperature"]
    heat = v["shot_mass"] * (v["specific_heat"] * drop + v["latent_heat"])
    rest = heat - v["spray_heat"]
    if rest <= 0.0:
        raise scope_error(CALC_ID, "the spray takes more heat than the shot brings.", "Check spray_heat.")
    jump = v["wall_temperature"] - v["coolant_temperature"]
    per_length = v["transfer_coefficient"] * math.pi * v["channel_diameter"] / 1000.0 * jump / 1e6  # kW/mm
    channels = per_length * v["channel_length"]
    cycle = rest / (channels + v["surface_loss"])
    length = 0.0
    if v["cycle_time"] is not None:
        length = max(0.0, rest / v["cycle_time"] - v["surface_loss"]) / per_length
        if v["cycle_time"] < cycle * (1.0 - 1e-9):
            ctx.warn("die_gets_hotter", "The cycle wanted is shorter: the die gets hotter until the balance holds.")
    return {
        "shot_heat": heat,
        "channel_flow": channels,
        "shortest_cycle": cycle,
        "shots_per_hour": 3600.0 / cycle,
        "needed_length": length,
        "cooling_share": 100.0 * channels * cycle / heat,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat balance and cycle time of a die casting die",
        version="1.0.0",
        summary="Heat that one shot leaves in the die, the heat its cooling channels, spray and surface take away, and the shortest cycle at a steady die temperature or the channel length for a wanted cycle.",
        keywords=(
            "die temperature",
            "die casting cycle time",
            "cooling channel",
            "heat balance",
            "模具热平衡",
            "压铸模冷却",
            "循环时间",
            "冷却水道",
        ),
        inputs=(
            Param(
                "shot_mass", "Mass of metal of one shot.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Mean specific heat of the metal.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("latent_heat", "Latent heat of the metal.", unit="kJ/kg", symbol="h_l", hard_min=0.0),
            Param(
                "pouring_temperature",
                "Temperature of the metal in the cavity.",
                unit="degC",
                symbol="T_m",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "ejection_temperature",
                "Mean temperature of the part when it is ejected.",
                unit="degC",
                symbol="T_e",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "spray_heat",
                "Heat the spray takes per cycle.",
                unit="kJ",
                symbol="E_s",
                required=False,
                default=0.0,
                default_reason="no spray",
                hard_min=0.0,
            ),
            Param(
                "surface_loss",
                "Heat flow lost to air and machine.",
                unit="kW",
                symbol="P_a",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "channel_diameter",
                "Diameter of the cooling channels.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "channel_length",
                "Total length of the channels.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "transfer_coefficient",
                "Heat transfer coefficient in the channels.",
                unit="W/(m**2*K)",
                symbol="α_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_temperature",
                "Temperature of the channel wall.",
                unit="degC",
                symbol="T_w",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "coolant_temperature",
                "Mean temperature of the coolant.",
                unit="degC",
                symbol="T_c",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "cycle_time",
                "Cycle wanted.",
                unit="s",
                symbol="t_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shot_heat", "Heat of one shot.", "kJ", "E"),
            Output("channel_flow", "Heat flow into the channels.", "kW", "P_c"),
            Output("shortest_cycle", "Shortest cycle at a steady die temperature.", "s", "t_m"),
            Output("shots_per_hour", "Shots per hour at this cycle.", "1/hour", "n_h"),
            Output("needed_length", "Channel length for the cycle wanted; zero without one.", "mm", "l_n"),
            Output("cooling_share", "Share of the heat that goes into the channels.", "percent", "x_c"),
        ),
        formulas=(
            "E = m·(c·(T_m − T_e) + h_l)",
            "P_c = α_w·π·d·l·(T_w − T_c)",
            "t_m = (E − E_s)/(P_c + P_a)",
        ),
        assumptions=(
            "The die has reached its steady state; the heat of a cycle leaves within the cycle.",
            "One wall temperature holds for all channels.",
        ),
        limitations=(
            "The part itself must also have time to freeze; this balance looks at the die only.",
            "The transfer coefficient falls when scale grows in the channels.",
            "Hot spots need their own check, because the balance holds only for the whole die.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Y-7207",
            "mechanical/Y-7101",
        ),
        formula=_formula,
    )
)
