"""mechanical/P-414 — steam line velocity, pressure drop and size for a target velocity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p123_steam_properties import IF97, P_SAT_MAX, P_SAT_MIN, T0, T_MAX, region2, saturation_temperature

CALC_ID = "mechanical/P-414"

DARCY = Source(
    title="Darcy-Weisbach equation with the fully rough friction factor",
    license_status="public_domain",
    note="Δp = (f·L/D + ΣK)·ρ·v²/2 with f = (2·log10(3.7·D/ε))⁻², the limit of the Colebrook equation at high "
    "Reynolds number (von Kármán rough-pipe law). Steam lines run at Reynolds numbers of 10⁵ to 10⁷, where f "
    "is at or slightly above this value, so the pressure drop is slightly underestimated in smooth, small or "
    "lightly loaded lines. Steam density from IAPWS-IF97 (mechanical/P-123).",
)


def _formula(v, ctx):
    p = v["pressure"] / 1000.0
    if p < P_SAT_MIN or p > P_SAT_MAX:
        raise CalcError(
            "out_of_scope",
            "The pressure is outside the range covered (0.6117 kPa to 16.53 MPa absolute).",
            hint="The pressure is absolute: add atmospheric pressure to a gauge reading.",
        )
    t_sat = saturation_temperature(p)
    t_c = v["temperature"]
    if t_c is None:
        temp = t_sat
    else:
        temp = t_c + T0
        if temp < t_sat - 1e-6:
            raise CalcError(
                "invalid_value",
                f"The temperature is below the saturation temperature at this pressure ({t_sat - T0:.1f} °C), "
                "so the fluid would be water.",
                hint="Leave temperature out for dry saturated steam.",
            )
        if temp > T_MAX:
            raise CalcError(
                "out_of_scope",
                "Steam temperatures above 800 °C are not covered.",
                hint="Check the temperature and its unit.",
            )
        temp = max(temp, t_sat)
    rho = 1.0 / region2(temp, p)["v"]
    mass = v["mass_flow"] / 3600.0
    d = v["inside_diameter"] * 1e-3
    rel = v["roughness"] / v["inside_diameter"]
    if rel >= 0.05:
        raise CalcError(
            "out_of_scope",
            "The relative roughness is 0.05 or more, outside the range of the rough-pipe friction law.",
            hint="Check the roughness and its unit; commercial steel is about 0.046 mm.",
        )
    velocity = mass / (rho * math.pi / 4.0 * d**2)
    f = v["friction_factor"]
    if f is None:
        f = (2.0 * math.log10(3.7 / rel)) ** -2
    drop = (f * v["length"] / d + v["fittings_k"]) * rho * velocity**2 / 2.0
    out = {
        "velocity": velocity,
        "pressure_drop": drop / 1e3,
        "pressure_drop_per_100m": f * 100.0 / d * rho * velocity**2 / 2.0 / 1e3,
        "density": rho,
        "friction_factor_used": f,
        "saturation_temperature": t_sat - T0,
    }
    fraction = drop / (p * 1e6)
    out["pressure_drop_fraction"] = fraction * 100.0
    if fraction > 0.1:
        ctx.warn(
            "large_pressure_drop",
            f"The pressure drop is {fraction:.0%} of the inlet pressure. Above about 10 % the density change "
            "matters: split the line into sections or use mechanical/P-405.",
        )
    target = v["target_velocity"]
    if target is not None:
        out["diameter_for_target_velocity"] = math.sqrt(4.0 * mass / (math.pi * rho * target)) * 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam pipe velocity and pressure drop",
        version="1.0.0",
        summary=(
            "Velocity and frictional pressure drop of saturated or superheated steam in a pipe, with the "
            "steam density from IAPWS-IF97 and the Darcy-Weisbach equation using the fully rough friction "
            "factor, plus the inside diameter that gives a chosen velocity."
        ),
        keywords=(
            "steam pipe sizing",
            "steam velocity",
            "steam line pressure drop",
            "saturated steam pipe",
            "superheated steam pipe",
            "蒸汽管压降",
            "蒸汽流速",
            "蒸汽管径",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Steam mass flow.",
                unit="kg/h",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Absolute steam pressure at the pipe inlet.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Steam temperature. Optional: dry saturated steam is assumed when omitted.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the pipe.", unit="m", symbol="L", hard_min=0.0),
            Param(
                "roughness",
                "Absolute roughness of the pipe wall (mechanical/P-106): new commercial steel is about "
                "0.046 mm. No default.",
                unit="mm",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fittings_k",
                "Sum of resistance coefficients of valves and fittings. Give 0 if none; there is no default.",
                symbol="ΣK",
                hard_min=0.0,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor. Optional: overrides the fully rough value when given.",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "target_velocity",
                "Velocity to size for. Optional: when given, the inside diameter that gives it is returned.",
                unit="m/s",
                symbol="v_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("velocity", "Steam velocity at inlet conditions.", "m/s", "v"),
            Output("pressure_drop", "Frictional pressure drop of pipe and fittings.", "kPa", "Δp"),
            Output("pressure_drop_per_100m", "Pressure drop of 100 m of straight pipe.", "kPa", "Δp_100"),
            Output("pressure_drop_fraction", "Pressure drop as a percentage of inlet pressure.", "percent", "r"),
            Output("diameter_for_target_velocity", "Inside diameter for the target velocity.", "mm", "D_t"),
            Output("density", "Steam density at inlet conditions.", "kg/m**3", "ρ", intermediate=True),
            Output("friction_factor_used", "Darcy friction factor used.", "", "f", intermediate=True),
            Output("saturation_temperature", "Saturation temperature at the pressure.", "degC", "T_sat"),
        ),
        formulas=(
            "v = 4·ṁ/(π·D²·ρ)",
            "f = (2·log10(3.7·D/ε))⁻²",
            "Δp = (f·L/D + ΣK)·ρ·v²/2",
            "D_t = √(4·ṁ/(π·ρ·v_t))",
        ),
        assumptions=(
            "Dry steam with the density at inlet conditions held constant along the pipe.",
            "Fully rough turbulent flow, unless a friction factor is given.",
            "No elevation term: the static head of steam is negligible.",
        ),
        limitations=(
            "Valid while the pressure drop stays below about 10 % of the inlet pressure; beyond that the "
            "steam expands and accelerates, and a compressible calculation is needed.",
            "Wet steam and condensate carry-over are not modelled.",
            "Velocity limits are left to the user: common practice is roughly 25 to 40 m/s for saturated "
            "steam mains and higher for superheated steam, lower for wet or small-bore lines; these figures "
            "are general guidance from memory, not from a cited standard.",
            "Pressures up to 16.53 MPa absolute and temperatures up to 800 °C.",
        ),
        sources=(DARCY, IF97),
        related=("mechanical/P-123", "mechanical/P-304", "mechanical/P-405", "mechanical/P-415"),
        formula=_formula,
    )
)
