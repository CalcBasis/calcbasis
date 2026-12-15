"""mechanical/P-404 — speed of sound in a gas, Mach number and critical pressure ratio."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term

CALC_ID = "mechanical/P-404"

ISENTROPIC = Source(
    title="Isentropic relations of a perfect gas: speed of sound and critical (choking) pressure ratio",
    license_status="public_domain",
    note="c = √(k·Z·R·T/M); p*/p_0 = (2/(k+1))^(k/(k−1)); T*/T_0 = 2/(k+1). Standard compressible flow results, "
    "for example NACA Report 1135, Equations, Tables, and Charts for Compressible Flow (1953).",
    url="https://ntrs.nasa.gov/citations/19930091059",
)


def critical_pressure_ratio(k: float) -> float:
    return (2.0 / (k + 1.0)) ** (k / (k - 1.0))


def _formula(v, ctx):
    k = v["heat_capacity_ratio"]
    c = math.sqrt(k * gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"]))
    out = {
        "speed_of_sound": c,
        "critical_pressure_ratio": critical_pressure_ratio(k),
        "critical_temperature_ratio": 2.0 / (k + 1.0),
    }
    if v["velocity"] is not None:
        mach = v["velocity"] / c
        out["mach_number"] = mach
        if mach >= 1.0:
            ctx.warn(
                "sonic_or_supersonic",
                f"Mach {mach:.2f}: flow in a pipe of constant bore cannot exceed Mach 1; check the velocity and "
                "the density it was calculated with.",
            )
        elif mach > 0.3:
            ctx.warn(
                "compressible_flow",
                f"Mach {mach:.2f} is above 0.3: density changes along the line are significant and an "
                "incompressible pressure-drop calculation is no longer adequate (mechanical/P-405).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed of sound, Mach number and critical pressure ratio of a gas",
        version="1.0.0",
        summary=(
            "Speed of sound in a gas, c = √(k·Z·R·T/M), the Mach number of a given velocity, and the critical "
            "pressure ratio (2/(k+1))^(k/(k−1)) below which flow through a nozzle, orifice or valve is choked."
        ),
        keywords=(
            "speed of sound in gas",
            "sonic velocity",
            "Mach number",
            "critical pressure ratio",
            "choked flow pressure ratio",
            "声速",
            "马赫数",
            "临界压力比",
        ),
        inputs=(
            TEMPERATURE,
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            COMPRESSIBILITY,
            Param(
                "velocity",
                "Gas velocity, to get the Mach number. Optional.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("speed_of_sound", "Speed of sound at the given temperature.", "m/s", "c"),
            Output("mach_number", "Velocity over speed of sound, when a velocity is given.", "1", "Ma"),
            Output(
                "critical_pressure_ratio",
                "Throat pressure over upstream stagnation pressure at choking.",
                "1",
                "r_c",
            ),
            Output(
                "critical_temperature_ratio",
                "Throat temperature over upstream stagnation temperature at choking (absolute temperatures).",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "c = √(k·Z·R·T/M)",
            "Ma = v/c",
            "r_c = (2/(k + 1))^(k/(k − 1))",
        ),
        assumptions=(
            "Perfect gas with constant k; Z enters as a simple correction to the gas constant.",
            "Single-phase gas; no droplets or solids.",
        ),
        limitations=(
            "For real gases at high pressure the isentropic exponent differs from cp/cv; use the isentropic "
            "exponent there.",
            "Steam near saturation and two-phase mixtures have much lower sonic velocities.",
        ),
        sources=(ISENTROPIC,),
        related=("mechanical/P-401", "mechanical/P-408", "mechanical/P-405"),
        formula=_formula,
    )
)
