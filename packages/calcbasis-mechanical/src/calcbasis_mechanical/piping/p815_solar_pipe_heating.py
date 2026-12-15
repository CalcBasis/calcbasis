"""mechanical/P-815 — temperature reached by a pipe with no flow under solar radiation."""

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
    SURFACE_DIAMETER,
    WIND_SPEED,
    check_rayleigh,
    surface_coefficients,
)

CALC_ID = "mechanical/P-815"

SOLAR_BALANCE = Source(
    title="Steady heat balance of a cylinder in sunlight",
    license_status="own_derivation",
    note="Per unit length a cylinder intercepts sunlight on its projected width D and loses heat from its "
    "whole surface π·D: α_s·G·D = h·π·D·(T_s − T_a), so T_s − T_a = α_s·G/(π·h), with h the combined "
    "convection and radiation coefficient of mechanical/P-801 at the surface temperature found. The balance "
    "is solved by bisection. Reflected ground radiation and a clear sky colder than the air are not included.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] / 1e3
    ta = v["ambient_temperature"]
    absorbed = v["solar_absorptivity"] * v["solar_irradiance"]  # W/m² of projected area

    def excess(ts: float) -> float:
        s = surface_coefficients(d, ts, ta, v["emissivity"], v["wind_speed"], v["air_pressure"])
        return s["h"] * math.pi * (ts - ta) - absorbed

    lo, hi = ta, ta + 400.0
    if absorbed <= 0.0:
        ts = ta
    else:
        if excess(hi) < 0.0:
            raise CalcError(
                "out_of_scope",
                "The balance gives a surface more than 400 K above the air, outside the surface model.",
                hint="Check the irradiance (W/m², about 1000 at most on the ground) and the absorptivity.",
            )
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if excess(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        ts = 0.5 * (lo + hi)
    s = surface_coefficients(d, ts, ta, v["emissivity"], v["wind_speed"], v["air_pressure"])
    check_rayleigh(s["rayleigh"], CALC_ID)
    if ts > 60.0:
        ctx.warn(
            "hot_surface",
            f"The surface reaches about {ts:.0f} °C; surfaces above about 60 °C within reach are a burn hazard.",
        )
    if ts - ta > 5.0:
        ctx.warn(
            "check_blocked_in_liquid",
            f"With no flow the contents warm by about {ts - ta:.0f} K. A section that can be blocked in full of "
            "liquid needs thermal relief (mechanical/P-232 for the pressure rise, P-911 for the relief rate).",
        )
    return {
        "surface_temperature": ts,
        "temperature_rise": ts - ta,
        "absorbed_heat_per_length": absorbed * d,
        "surface_coefficient": s["h"],
        "convection_coefficient": s["h_conv"],
        "radiation_coefficient": s["h_rad"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solar heating of a pipe with no flow",
        version="1.0.0",
        summary=(
            "Steady temperature of a bare, uninsulated pipe standing in sunlight with no flow, from the balance "
            "between absorbed solar radiation on the projected width and loss by convection and radiation "
            "from the whole surface: T_s − T_a = α_s·G/(π·h). The surface coefficient is that of "
            "mechanical/P-801, solved at the temperature found."
        ),
        keywords=(
            "solar heating of pipe",
            "pipe temperature in sunlight",
            "solar radiation design temperature",
            "blocked-in line solar heating",
            "sun-exposed piping",
            "太阳辐射升温",
            "日照管道温度",
            "封闭管段受热",
        ),
        inputs=(
            SURFACE_DIAMETER,
            Param(
                "solar_irradiance",
                "Solar irradiance on a surface facing the sun. Clear-sky peak values at ground level are "
                "about 900 to 1050 W/m²; use the site design value. No default.",
                unit="W/m**2",
                symbol="G",
                hard_min=0.0,
                hard_max=1400.0,
                range_reason="1361 W/m² is the irradiance outside the atmosphere.",
            ),
            Param(
                "solar_absorptivity",
                "Fraction of sunlight the surface absorbs. Roughly 0.9 for black or rusted steel, 0.7 to 0.8 "
                "for dark and grey paints, 0.2 to 0.3 for white paint, 0.3 to 0.5 for weathered aluminium or "
                "galvanised cladding. It is a different property from the emissivity. No default.",
                symbol="α_s",
                hard_min=0.0,
                hard_max=1.0,
            ),
            EMISSIVITY,
            AMBIENT_TEMPERATURE,
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("surface_temperature", "Steady mean temperature of the pipe.", "degC", "T_s"),
            Output("temperature_rise", "Rise above the air temperature.", "delta_degC", "ΔT"),
            Output("absorbed_heat_per_length", "Solar heat absorbed per metre of pipe.", "W/m", "q_s"),
            Output("surface_coefficient", "Combined surface coefficient.", "W/(m**2*K)", "h"),
            Output("convection_coefficient", "Convection part.", "W/(m**2*K)", "h_c", intermediate=True),
            Output("radiation_coefficient", "Radiation part.", "W/(m**2*K)", "h_r", intermediate=True),
        ),
        formulas=(
            "α_s·G·D = h·π·D·(T_s − T_a)",
            "T_s − T_a = α_s·G/(π·h)",
            "q_s = α_s·G·D",
            "h = h_c + h_r at T_s (mechanical/P-801)",
        ),
        assumptions=(
            "Steady state with no flow: the pipe and its contents are at one temperature.",
            "Direct sunlight on the projected width only; no reflection from the ground or nearby surfaces.",
            "The surroundings seen by radiation are at the air temperature.",
            "Horizontal bare pipe; the wall conducts well enough to even out the temperature around it.",
        ),
        limitations=(
            "The sunlit side of a thin-walled or empty pipe runs hotter than this mean value.",
            "The steady value takes hours to reach in a liquid-filled line; a short exposure gives less.",
            "A clear night sky is much colder than the air, so this model does not give night-time cooling.",
            "Insulated pipe needs the cladding temperature from this balance and then mechanical/P-802.",
            "Pipe racks shade lower tiers; reflective ground or walls add to the load.",
        ),
        sources=(SOLAR_BALANCE, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-801", "mechanical/P-232", "mechanical/P-911"),
        formula=_formula,
    )
)
