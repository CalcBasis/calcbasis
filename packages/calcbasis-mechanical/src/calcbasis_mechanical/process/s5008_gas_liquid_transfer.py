"""mechanical/S-5008 — oxygen transfer in an aerated stirred tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KLA, MECHANICS, positive

CALC_ID = "mechanical/S-5008"

CONSTANTS = {"water": (0.026, 0.4, 0.5), "electrolyte": (0.002, 0.7, 0.2)}


def _formula(v, ctx):
    k, a, b = CONSTANTS[v["liquid"]]
    area = math.pi * (v["tank_diameter"] / 1000.0) ** 2 / 4.0
    speed = v["gas_flow"] / 3600.0 / area
    power = v["gassed_power"] * 1000.0 / v["liquid_volume"]
    kla = k * power**a * speed**b
    out = {
        "transfer_coefficient": kla,
        "transfer_coefficient_hourly": kla * 3600.0,
        "specific_power": power,
        "gas_velocity": speed * 1000.0,
        "gas_rate": v["gas_flow"] / 60.0 / v["liquid_volume"],
    }
    if v["saturation"] is not None:
        if v["dissolved"] >= v["saturation"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the liquid must hold less gas than at saturation.",
                hint="Check whether saturation and dissolved were swapped.",
            )
        rate = kla * 3600.0 * (v["saturation"] - v["dissolved"]) / 1000.0
        out["transfer_rate"] = rate
        out["total_transfer"] = rate * v["liquid_volume"]
        out["transfer_per_energy"] = out["total_transfer"] / v["gassed_power"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas-liquid mass transfer (kLa) in an aerated stirred tank",
        version="1.0.0",
        summary=(
            "Volumetric mass transfer coefficient kLa of a stirred tank with gas blown in, from the power per "
            "volume and the gas velocity after Van't Riet, and the amount of oxygen or other gas that dissolves "
            "per hour. For water and for salt solutions."
        ),
        keywords=(
            "kLa",
            "volumetric mass transfer coefficient",
            "oxygen transfer rate",
            "aerated stirred tank",
            "Van't Riet",
            "fermenter aeration",
            "bioreactor oxygen",
            "体积传质系数",
            "氧传递速率",
            "通气搅拌",
            "发酵罐",
            "曝气搅拌",
            "气液传质",
        ),
        inputs=(
            positive(
                "gassed_power",
                "Shaft power at the impeller while gas is blown in. It is lower than without gas.",
                "kW",
                "P_g",
            ),
            positive("liquid_volume", "Liquid in the tank.", "m**3", "V"),
            positive("gas_flow", "Gas flow at the pressure and temperature in the tank.", "m**3/h", "Q_g"),
            positive("tank_diameter", "Inside diameter of the tank.", "mm", "T_k"),
            Param(
                "liquid",
                "Water in which bubbles merge, or a salt solution that keeps them small.",
                kind="choice",
                choices=("water", "electrolyte"),
                required=False,
                default="water",
                default_reason="the lower value in most cases",
            ),
            positive(
                "saturation",
                "Gas content of the liquid at saturation, for the transfer rate.",
                "g/m**3",
                "c_s",
                required=False,
            ),
            Param(
                "dissolved",
                "Gas content that is kept in the liquid.",
                unit="g/m**3",
                symbol="c_l",
                required=False,
                default=0.0,
                default_reason="all gas is used up at once",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("transfer_coefficient", "Volumetric mass transfer coefficient.", "1/s", "k_La"),
            Output("transfer_coefficient_hourly", "The same per hour.", "1/h", "k_h"),
            Output("specific_power", "Power per volume of liquid.", "W/m**3", "P_V"),
            Output("gas_velocity", "Gas flow over the cross-section of the tank.", "mm/s", "v_s"),
            Output("gas_rate", "Gas volume per liquid volume and minute (vvm).", "1/min", "q_v"),
            Output("transfer_rate", "Gas dissolved per volume and hour.", "kg/(m**3*h)", "r_o"),
            Output("total_transfer", "Gas dissolved per hour.", "kg/h", "W_o"),
            Output("transfer_per_energy", "Gas dissolved per energy of the shaft.", "kg/(kW*h)", "e_o"),
        ),
        formulas=(
            "P_V = P_g/V, v_s = 4·Q_g/(π·T_k²), q_v = Q_g/V",
            "k_La = 0.026·P_V^0.4·v_s^0.5 for water, in 1/s with W/m³ and m/s",
            "k_La = 0.002·P_V^0.7·v_s^0.2 for salt solutions",
            "k_h = 3600·k_La",
            "r_o = k_La·(c_s − c_l), W_o = r_o·V, e_o = W_o/P_g",
        ),
        assumptions=(
            ("The liquid is as thin as water and evenly mixed; the impeller is not flooded with gas."),
            ("The gas content is the same everywhere, so c_s holds for the whole tank."),
        ),
        limitations=(
            ("Published values scatter by several ten per cent; antifoam, cells and solids change them strongly."),
            ("The correlations give no trace of the impeller type and do not hold for viscous broths."),
            ("Use the power with gas. The power without gas gives too high a value."),
        ),
        sources=(
            KLA,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5004",
            "mechanical/S-5012",
        ),
        formula=_formula,
    )
)
