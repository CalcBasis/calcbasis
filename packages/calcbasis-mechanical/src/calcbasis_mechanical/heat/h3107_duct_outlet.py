"""mechanical/H-3107 — temperature of a fluid along a duct."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._convection import AHTT_DUCT, ENERGY

CALC_ID = "mechanical/H-3107"


def _formula(v, ctx):
    stream = v["mass_flow"] * v["specific_heat"]
    around, start, wanted = v["heated_perimeter"] / 1000.0, v["inlet_temperature"], v["wanted_temperature"]
    h, flux = v["coefficient"], v["heating"] == "flux"
    needs = ("heat_flux",) if flux else ("coefficient", "outer_temperature")
    if any(v[n] is None for n in needs):
        raise CalcError(
            "missing_input", f"{CALC_ID}: this heating needs {' and '.join(needs)}.", hint="Give all of them."
        )
    out = {}
    if flux:
        q = v["heat_flux"]
        end = start + q * around * v["length"] / stream
        if h is not None:
            out["end_wall_temperature"] = end + q / h
        if min(end, out.get("end_wall_temperature", end)) < -273.15:
            raise scope_error(CALC_ID, "the fluid or the wall falls below absolute zero.", "Check the heat flux.")
        if wanted is not None:
            if q * (wanted - start) <= 0.0:
                raise scope_error(CALC_ID, "the heat flux leads away from the wanted temperature.", "Check its sign.")
            out["needed_length"] = stream * (wanted - start) / (q * around)
    else:
        gap = v["outer_temperature"] - start
        units = h * around * v["length"] / stream
        effectiveness = -math.expm1(-units)
        end = start + effectiveness * gap
        out = {
            "transfer_units": units,
            "effectiveness": effectiveness,
            "mean_difference": gap * effectiveness / units,
        }
        if wanted is not None:
            left = v["outer_temperature"] - wanted
            if gap * left <= 0.0 or gap * (wanted - start) <= 0.0:
                raise scope_error(
                    CALC_ID,
                    "the wanted temperature does not lie between inlet and outer temperature.",
                    "The fluid only comes near the outer temperature.",
                )
            out["needed_length"] = stream / (h * around) * math.log(gap / left)
    return {**out, "outlet_temperature": end, "heat_flow": stream * (end - start)}


register(
    Calculation(
        id=CALC_ID,
        name="Outlet temperature of a fluid in a duct or channel of any shape",
        version="1.0.0",
        summary=(
            "Outlet temperature and heat flow of a fluid that passes a duct with an even wall or outside "
            "temperature or an even heat flux, and the length for a wanted outlet temperature, for any cross "
            "section."
        ),
        keywords=(
            "fluid outlet temperature in a duct",
            "constant wall temperature pipe",
            "single stream heat exchanger",
            "NTU of a heated tube",
            "bulk temperature along a channel",
            "流体出口温度",
            "恒壁温管道",
            "恒热流加热管",
            "沿程温度变化",
            "加热管长度",
        ),
        inputs=(
            Param(
                "heating",
                "Even wall or outside temperature, or even heat flux.",
                kind="choice",
                choices=("temperature", "flux"),
            ),
            positive("mass_flow", "Mass flow.", "kg/s", "q_m"),
            positive("specific_heat", "Specific heat of the fluid.", "J/(kg*K)", "c"),
            temperature("inlet_temperature", "Mean temperature of the fluid at the inlet.", "t_1"),
            positive("heated_perimeter", "Perimeter through which heat passes.", "mm", "P_h"),
            positive("length", "Length of the duct.", "m", "L"),
            coefficient(
                "coefficient",
                "Mean coefficient between fluid and wall, or overall coefficient to the outside.",
                "h",
                required=False,
            ),
            temperature(
                "outer_temperature",
                "Temperature of the wall, or of the outside when the coefficient is an overall one.",
                "t_w",
                required=False,
            ),
            Param(
                "heat_flux",
                "Heat flux into the fluid, when that is even; negative for cooling.",
                unit="W/m**2",
                symbol="q_w",
                required=False,
            ),
            temperature(
                "wanted_temperature", "Outlet temperature wanted, for the length it needs.", "t_d", required=False
            ),
        ),
        outputs=(
            Output("outlet_temperature", "Mean temperature of the fluid at the outlet.", "degC", "t_2"),
            Output("heat_flow", "Heat flow into the fluid.", "W", "Q"),
            Output("transfer_units", "Number of transfer units.", "1", "NTU"),
            Output("effectiveness", "Share of the greatest possible change of temperature.", "1", "ε_h"),
            Output("mean_difference", "Logarithmic mean of the temperature difference.", "delta_degC", "Δt_m"),
            Output("end_wall_temperature", "Temperature of the wall at the outlet, for an even flux.", "degC", "t_we"),
            Output("needed_length", "Length for the wanted outlet temperature.", "m", "L_n"),
        ),
        formulas=(
            "temperature: NTU = h·P_h·L/(q_m·c), ε_h = 1 − exp(−NTU)",
            "temperature: t_2 = t_1 + ε_h·(t_w − t_1), Δt_m = (t_w − t_1)·ε_h/NTU",
            "flux: t_2 = t_1 + q_w·P_h·L/(q_m·c), t_we = t_2 + q_w/h",
            "Q = q_m·c·(t_2 − t_1)",
            "L_n = (q_m·c/(h·P_h))·ln[(t_w − t_1)/(t_w − t_d)] (temperature), q_m·c·(t_d − t_1)/(q_w·P_h) (flux)",
        ),
        assumptions=(
            "Steady flow without change of phase; heat along the axis is small.",
            "Coefficient and specific heat are means over the length.",
        ),
        limitations=(
            "Heat from friction is not included.",
            "Two streams that both change temperature need mechanical/V-9006.",
        ),
        sources=(
            AHTT_DUCT,
            ENERGY,
        ),
        related=(
            "mechanical/H-3108",
            "mechanical/H-3101",
            "mechanical/H-3106",
            "mechanical/P-808",
            "mechanical/V-9006",
        ),
        formula=_formula,
    )
)
