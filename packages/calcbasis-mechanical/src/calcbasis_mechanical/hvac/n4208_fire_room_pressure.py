"""mechanical/N-4208 — pressure of a fire room from buoyancy and expansion."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, ZERO, missing, scope_error
from ._smoke import AIR_GAS, COEFFICIENT, PRESSURE, column

CALC_ID = "mechanical/N-4208"


def _formula(v, ctx):
    hot, cold = v["fire_temperature"] + ZERO, v["ambient_temperature"] + ZERO
    if hot <= cold:
        raise scope_error(CALC_ID, "the room is not warmer than its surroundings.", "Check the temperatures.")
    ratio = hot / cold
    out = {
        "buoyancy_pressure": column(v["ambient_temperature"], v["fire_temperature"], v["atmospheric_pressure"])
        * v["height"],
        "expansion_ratio": ratio,
    }
    if v["air_flow"] is not None:
        smoke = out["smoke_flow"] = ratio * v["air_flow"]
        if v["leakage_area"] is not None:
            density = 1000.0 * v["atmospheric_pressure"] / (AIR_GAS * hot)
            pressure = density / 2.0 * (smoke / (v["flow_coefficient"] * v["leakage_area"])) ** 2
            if pressure > 5000.0:
                raise scope_error(CALC_ID, "the gases would burst the room.", "Give the real gaps or a smaller flow.")
            out["expansion_pressure"] = pressure
    elif v["leakage_area"] is not None:
        raise missing(CALC_ID, "the gaps are given without the air flow.", "Give air_flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure of a fire room: buoyancy and expansion of the hot gases (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Pressure with which hot gases push out of a fire room above its neutral plane, the growth of the air "
            "volume by heating, and the extra pressure in a tight room when the expanded gas has to leave through "
            "its gaps."
        ),
        keywords=(
            "fire buoyancy pressure",
            "smoke expansion",
            "fire compartment pressure",
            "volumetric expansion of fire gases",
            "smoke leakage around doors",
            "火灾浮力压差",
            "烟气膨胀",
            "着火房间压力",
            "热膨胀 体积流量",
            "门缝 窜烟",
        ),
        inputs=(
            Param(
                "fire_temperature",
                "Temperature in the fire room.",
                unit="degC",
                symbol="t_f",
                hard_min=0.0,
                hard_max=1400.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature around it.",
                unit="degC",
                symbol="t_0",
                hard_min=-40.0,
                hard_max=60.0,
                default=20.0,
                default_reason="usual room temperature",
            ),
            Param(
                "height",
                "Height above the neutral plane, for example that of the top of a door.",
                unit="m",
                symbol="h",
                hard_min=0.0,
            ),
            Param(
                "air_flow",
                "Air that enters the fire room.",
                unit="m**3/s",
                symbol="V_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "leakage_area",
                "Area of the gaps through which the gases leave; only for a tight room.",
                unit="m**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            COEFFICIENT,
            PRESSURE,
        ),
        outputs=(
            Output("buoyancy_pressure", "Pressure in the fire room above that around it at this height.", "Pa", "Δp_b"),
            Output("expansion_ratio", "Volume of the gases over that of the air.", "1", "x_v"),
            Output("smoke_flow", "Gases that leave the room.", "m**3/s", "V_s"),
            Output("expansion_pressure", "Extra pressure that drives them through the gaps.", "Pa", "Δp_e"),
        ),
        formulas=(
            "Δp_b = (g·p_a/R)·(1/T_0 − 1/T_f)·h, R = 287 J/(kg·K), T in K",
            "x_v = T_f/T_0",
            "V_s = x_v·V_i",
            "Δp_e = (ρ_f/2)·[V_s/(C·A_e)]², ρ_f = p_a/(R·T_f)",
        ),
        assumptions=("The room has one temperature. The mass of the burnt fuel is left out.",),
        limitations=(
            "With an open door or window the gases leave freely: then leave out the gaps.",
            "In a sealed room the fire runs short of air, so the extra pressure lasts only a short time.",
            ("To hold back this smoke, the pressure in the protected space must be higher than the buoyancy pressure."),
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-4207",
            "mechanical/N-4205",
            "mechanical/N-4210",
        ),
        formula=_formula,
    )
)
