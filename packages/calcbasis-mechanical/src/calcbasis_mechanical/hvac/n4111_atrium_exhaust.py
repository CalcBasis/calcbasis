"""mechanical/N-4111 — exhaust of an atrium with a steady smoke layer."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NISTIR_5516, ZERO, missing, scope_error
from ._smoke import AIR_GAS, AMBIENT, CONVECTIVE, FIRE, PRESSURE

CALC_ID = "mechanical/N-4111"


def _formula(v, ctx):
    convective, ambient = v["convective_fraction"] * v["heat_release"], v["ambient_temperature"] + ZERO
    gas, heat = 1000.0 * v["atmospheric_pressure"] / AIR_GAS, v["specific_heat"]
    height, given = v["clear_height"], v["exhaust_flow"]
    if (height is None) == (given is None):
        raise missing(
            CALC_ID, "give either the clear height or the exhaust flow.", "One of them follows from the other."
        )
    if height is not None:
        mass = 0.071 * convective ** (1 / 3) * height ** (5 / 3) + 0.0018 * convective
    else:
        mass = (given * gas - convective / heat) / ambient
        extra = mass - 0.0018 * convective
        if extra <= 0.0:
            raise scope_error(CALC_ID, "the exhaust is too small to hold any clear height.", "Take a larger flow.")
        height = (extra / (0.071 * convective ** (1 / 3))) ** 0.6
    rise = convective / (mass * heat)
    flames = 0.166 * convective**0.4
    if height <= flames:
        ctx.warn("flames_in_layer", "The flames reach the smoke layer, where the plume equation does not hold.")
    if rise < 2.0:
        ctx.warn("weak_plume", "The smoke is less than 2 K warmer than the air, too little for these equations.")
    return {
        "volume_flow": mass * (ambient + rise) / gas,
        "mass_flow": mass,
        "smoke_temperature": v["ambient_temperature"] + rise,
        "plume_height": height,
        "flame_height": flames,
        "plume_diameter": height / 2.0,
        "cold_flow": mass * ambient / gas,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smoke exhaust of an atrium, or clear height at a given exhaust (NISTIR 5516)",
        version="1.0.0",
        summary=(
            "Exhaust flow that holds the smoke in an atrium at a clear height, or the clear height that a given "
            "exhaust can hold, after the simple plume equation, with the temperature of the smoke, the height of "
            "the flames and the width of the plume."
        ),
        keywords=(
            "atrium smoke exhaust",
            "steady clear height",
            "NFPA 92B",
            "simple plume equation",
            "atrium exhaust fan",
            "existing smoke exhaust check",
            "中庭机械排烟",
            "稳态清晰高度",
            "美国方法 排烟量",
            "中庭排烟量 NFPA",
        ),
        inputs=(
            FIRE,
            Param(
                "clear_height",
                "Clear height above the top of the fuel; leave out to get it from the exhaust.",
                unit="m",
                symbol="z_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exhaust_flow",
                "Exhaust flow at the temperature of the smoke; leave out to get it from the clear height.",
                unit="m**3/s",
                symbol="V_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CONVECTIVE,
            AMBIENT,
            PRESSURE,
            Param(
                "specific_heat",
                "Specific heat of the smoke.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.0,
                default_reason="value of the report",
            ),
        ),
        outputs=(
            Output("volume_flow", "Exhaust flow at the temperature of the smoke.", "m**3/s", "V"),
            Output("mass_flow", "Mass flow of the exhaust.", "kg/s", "M"),
            Output("smoke_temperature", "Temperature of the smoke layer without losses.", "degC", "t_p"),
            Output("plume_height", "Clear height above the fuel.", "m", "z"),
            Output("flame_height", "Height of the flames.", "m", "z_s"),
            Output("plume_diameter", "Width of the plume at the smoke layer.", "m", "D_p"),
            Output("cold_flow", "Make-up air at the temperature around the fire.", "m**3/s", "V_0"),
        ),
        formulas=(
            "Q_c = χ_c·Q",
            "M = 0.071·Q_c^(1/3)·z^(5/3) + 0.0018·Q_c",
            "t_p = t_0 + Q_c/(M·c_p)",
            "V = M·R·(t_p + 273.15)/p_a, V_0 = M·R·(t_0 + 273.15)/p_a, R = 287 J/(kg·K)",
            "z = z_h, or from V_g: M = [V_g·p_a/R − Q_c/c_p]/(t_0 + 273.15), solved for z",
            "z_s = 0.166·Q_c^(2/5), D_p = z/2",
        ),
        assumptions=(
            "The fire has a constant size and only the plume brings smoke into the layer.",
            "The layer loses no heat, which gives a larger volume and is on the safe side.",
            "The top of the fuel lies at the floor, unless the height is counted from the fuel.",
        ),
        limitations=(
            "Air must enter below the smoke to replace the exhaust.",
            "A single inlet can only take so much smoke: see mechanical/N-4104.",
            "Leave a deep enough layer above the clear height.",
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(NISTIR_5516,),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4007",
            "mechanical/N-4110",
            "mechanical/N-4104",
        ),
        formula=_formula,
    )
)
