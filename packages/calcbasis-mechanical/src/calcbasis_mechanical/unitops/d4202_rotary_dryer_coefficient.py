"""mechanical/D-4202 — volumetric heat transfer coefficient of a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ROTARY_DRYER, positive

CALC_ID = "mechanical/D-4202"

FOOT, POUND = 0.3048, 0.45359237
FLUX = 3600.0 / POUND * FOOT**2  # lb/(h·ft²) per kg/(s·m²)
BTU_FT3 = 1055.05585262 / 3600.0 / FOOT**3 * 1.8  # W/(m³·K) per Btu/(h·ft³·°F)
CORRELATIONS = {"power_067": (0.5, 0.67), "power_016": (15.0, 0.16)}


def _formula(v, ctx):
    flux, d = v["gas_mass_velocity"] / 3600.0, v["diameter"]
    factor, power = CORRELATIONS[v["correlation"]]
    coefficient = factor * (flux * FLUX) ** power / (d / FOOT) * BTU_FT3
    heat = 1.005 + 1.88 * v["mean_humidity"]
    unit = flux * heat * 1000.0 / coefficient
    out = {"volumetric_coefficient": coefficient, "transfer_unit_length": unit, "humid_heat": heat}
    if (v["heat_duty"] is None) != (v["mean_temperature_difference"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the length needs heat_duty and mean_temperature_difference together.",
            hint="Give both or neither.",
        )
    if v["heat_duty"] is not None:
        length = 1000.0 * v["heat_duty"] / (coefficient * math.pi / 4.0 * d**2 * v["mean_temperature_difference"])
        out["length"] = length
        out["length_ratio"] = length / d
        out["transfer_units"] = length / unit
        if not 4.0 <= length / d <= 15.0:
            ctx.warn("length_ratio", "Rotary dryers are usually 4 to 15 diameters long.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer: volumetric heat transfer coefficient",
        version="1.0.0",
        summary=(
            "Heat that a direct rotary dryer passes from gas to material per volume, the length of a transfer "
            "unit, and the length of the shell for a given duty."
        ),
        keywords=(
            "volumetric heat transfer coefficient",
            "length of transfer unit",
            "rotary dryer Ua",
            "rotary drum heat transfer",
            "体积传热系数",
            "传热单元长度",
            "转筒干燥器传热",
            "回转烘干机长度",
        ),
        inputs=(
            positive(
                "gas_mass_velocity", "Mass velocity of the gas over the empty cross section.", "kg/(m**2*hour)", "G_c"
            ),
            positive("diameter", "Inside diameter of the shell.", "m", "D"),
            Param(
                "correlation",
                "power_067 is 237·G^0.67/D, power_016 is the older 15·G^0.16/D in US units.",
                kind="choice",
                choices=("power_067", "power_016"),
                required=False,
                default="power_067",
                default_reason="first choice of the source",
            ),
            Param(
                "mean_humidity",
                "Mean of the humidities at both ends, kg per kg of dry gas.",
                unit="1",
                symbol="W_m",
                required=False,
                default=0.0,
                default_reason="dry gas",
                hard_min=0.0,
                hard_max=10.0,
            ),
            positive("heat_duty", "Heat from the gas to the material, for the length.", "kW", "Q", required=False),
            positive(
                "mean_temperature_difference",
                "Mean temperature difference between gas and material.",
                "delta_degC",
                "Δt_m",
                required=False,
            ),
        ),
        outputs=(
            Output("volumetric_coefficient", "Heat transfer coefficient per volume of the shell.", "W/(m**3*K)", "U_a"),
            Output("transfer_unit_length", "Length of one transfer unit.", "m", "L_T"),
            Output("humid_heat", "Humid heat of the gas.", "kJ/(kg*K)", "c_H"),
            Output("length", "Length of the shell for the duty.", "m", "L"),
            Output("length_ratio", "Length over diameter.", "1", "R_L"),
            Output("transfer_units", "Transfer units in this length.", "1", "n_T"),
        ),
        formulas=(
            "power_067: U_a = 0.5·g^0.67/δ·18.6295",
            "power_016: U_a = 15·g^0.16/δ·18.6295",
            "g = G_c/4.88243 in lb/(h·ft²), δ = D/0.3048 in ft",
            "c_H = 1.005 + 1.88·W_m, L_T = (G_c/3600)·c_H·1000/U_a",
            "L = 1000·Q/[U_a·(π/4)·D²·Δt_m], R_L = L/D, n_T = L/L_T",
        ),
        assumptions=(
            ("The dryer has flights that shower the material through the gas."),
            ("The whole volume of the shell counts, also at the ends."),
        ),
        limitations=(
            (
                "The coefficient depends on the flights, the speed and the filling, which the relations leave "
                "out; the two of them differ by a factor of two at high gas velocities. Use plant or pilot data "
                "when there are any."
            ),
            ("It does not hold for indirect dryers; see mechanical/D-4210."),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4201",
            "mechanical/D-4203",
            "mechanical/D-4210",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
