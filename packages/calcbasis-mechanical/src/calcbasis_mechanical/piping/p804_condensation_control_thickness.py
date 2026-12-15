"""mechanical/P-804 — insulation thickness that keeps a cold pipe's outer surface above the dew point."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
)
from .p802_insulated_pipe_heat_loss import (
    CONDUCTIVITY,
    CYLINDER_CONDUCTION,
    PIPE_DIAMETER,
    PIPE_TEMPERATURE,
    insulated_pipe,
)

CALC_ID = "mechanical/P-804"

MAGNUS = Source(
    title="Magnus formula for the dew point, with the coefficients of Alduchov and Eskridge (1996)",
    license_status="method_cited",
    note="T_d = 243.04·γ/(17.625 − γ) with γ = ln(RH/100) + 17.625·T/(243.04 + T), T in °C over water. The "
    "coefficients are quoted from memory of Alduchov and Eskridge, J. Appl. Meteorol. 35, 601–609, and were "
    "checked only against textbook dew points (20 °C at 50 % gives 9.3 °C; 30 °C at 80 % gives 26.2 °C). "
    "The paper was not read.",
)

MAX_THICKNESS = 2.0  # m, search limit


def dew_point(temperature_c: float, humidity_percent: float) -> float:
    gamma = math.log(humidity_percent / 100.0) + 17.625 * temperature_c / (243.04 + temperature_c)
    return 243.04 * gamma / (17.625 - gamma)


def _formula(v, ctx):
    tp, ta = v["pipe_temperature"], v["ambient_temperature"]
    td = dew_point(ta, v["relative_humidity"])
    target = td + v["dew_point_margin"]
    d = v["outside_diameter"] / 1e3
    if target >= ta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the dew point plus margin ({target:.2f} °C) is not below "
            f"the air temperature ({ta:g} °C), so no thickness keeps the surface above it. No result is returned.",
            hint="Lower the relative humidity or the margin; at saturation any colder surface condenses.",
        )

    def solve(thickness: float) -> dict:
        return insulated_pipe(
            d,
            [(thickness, v["insulation_conductivity"])],
            tp,
            ta,
            v["emissivity"],
            v["wind_speed"],
            v["air_pressure"],
            CALC_ID,
        )

    if tp >= target:
        ctx.warn(
            "no_insulation_needed",
            f"The pipe ({tp:g} °C) is not colder than the dew point plus margin ({target:.1f} °C); no insulation "
            "is needed to prevent condensation.",
        )
        return {
            "required_thickness": 0.0,
            "dew_point": td,
            "outer_diameter": v["outside_diameter"],
            "surface_temperature": tp,
        }
    if solve(MAX_THICKNESS)["surface_temperature"] < target:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: even {MAX_THICKNESS:g} m of this insulation leaves the "
            f"surface below {target:.1f} °C. No result is returned.",
            hint="Check the conductivity and its unit; very high humidity needs a vapour-tight system instead.",
        )
    lo, hi = 0.0, MAX_THICKNESS
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mid == 0.0 or solve(mid)["surface_temperature"] < target:
            lo = mid
        else:
            hi = mid
    r = solve(hi)
    if v["relative_humidity"] > 90.0:
        ctx.warn(
            "very_high_humidity",
            f"At {v['relative_humidity']:g} % relative humidity the dew point is only {ta - td:.1f} K below the "
            "air temperature and the thickness is very sensitive to it. Thickness alone is rarely an economic "
            "answer; rely on a sealed vapour barrier and accept occasional surface moisture.",
        )
    return {
        "required_thickness": hi * 1e3,
        "dew_point": td,
        "outer_diameter": r["outer_diameter"] * 1e3,
        "surface_temperature": r["surface_temperature"],
        "heat_gain_per_length": -r["per_length"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thickness to prevent condensation",
        version="1.0.0",
        summary=(
            "Smallest insulation thickness on a cold horizontal pipe that keeps the outer surface above the dew "
            "point of the surrounding air, using the heat balance of P-802 and the Magnus dew point formula. "
            "Returns the calculated thickness before rounding up to a commercial size."
        ),
        keywords=(
            "condensation control insulation",
            "anti-sweat insulation thickness",
            "dew point insulation",
            "cold pipe insulation thickness",
            "chilled water pipe insulation",
            "防结露保温厚度",
            "保冷厚度",
            "露点温度",
        ),
        inputs=(
            PIPE_DIAMETER,
            PIPE_TEMPERATURE,
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            Param(
                "relative_humidity",
                "Relative humidity of the surrounding air at the design condition. No default: use the humid "
                "design condition of the site, not the average.",
                unit="percent",
                symbol="RH",
                hard_min=1.0,
                hard_max=100.0,
            ),
            EMISSIVITY,
            Param(
                "dew_point_margin",
                "Margin by which the surface must stay above the dew point.",
                unit="delta_degC",
                symbol="ΔT_m",
                default=1.0,
                default_reason="a small allowance for humidity and temperature excursions; the project "
                "specification governs",
                hard_min=0.0,
                hard_max=10.0,
            ),
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("required_thickness", "Calculated minimum insulation thickness.", "mm", "s"),
            Output("dew_point", "Dew point of the surrounding air.", "degC", "T_d"),
            Output("outer_diameter", "Diameter over that insulation.", "mm", "D_o"),
            Output("surface_temperature", "Surface temperature at that thickness.", "degC", "T_s"),
            Output("heat_gain_per_length", "Heat gained by the line per metre at that thickness.", "W/m", "q_l"),
        ),
        formulas=(
            "γ = ln(RH/100) + 17.625·T_a/(243.04 + T_a); T_d = 243.04·γ/(17.625 − γ)",
            "Find s so that T_s(s) = T_d + ΔT_m, with D_o = D + 2·s",
            "(T_s − T_p)·2·π·k/ln(D_o/D) = π·D_o·h·(T_a − T_s)",
            "h = h_c + h_r, from the surface model of P-801 at T_s",
        ),
        assumptions=(
            "Same model as P-802: steady state, single horizontal pipe, one insulation layer, surroundings at "
            "the air temperature.",
            "Use still air: moving air warms the surface, so the default wind speed of zero is the safe choice.",
            "The emissivity is that of the finished outer surface. Bright metal cladding runs colder than a "
            "painted or non-metallic finish and needs more insulation.",
            "The insulation is dry and its vapour barrier is intact.",
        ),
        limitations=(
            "The result is not rounded: choose the next commercial thickness above it.",
            "Condensation inside the insulation from a damaged vapour barrier is not prevented by thickness.",
            "The conductivity is a constant: take it at the mean of the pipe and surface temperatures.",
            "Valves, flanges and supports that bridge the insulation are colder than the plain run and are "
            "where sweating starts.",
            "The dew point formula is over water and is used here between about −40 and 50 °C.",
        ),
        sources=(MAGNUS, CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-802", "mechanical/P-803", "mechanical/P-801"),
        formula=_formula,
    )
)
