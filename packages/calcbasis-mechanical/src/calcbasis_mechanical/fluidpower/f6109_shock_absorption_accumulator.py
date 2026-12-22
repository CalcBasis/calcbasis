"""mechanical/F-6109 — accumulator that stops a moving oil column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._accumulator import PRECHARGE
from ._common import pressure
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6109"

SHOCK = Source(
    title="CalcBasis derivation: energy balance of the stopped oil column and the gas",
    license_status="own_derivation",
    note="Kinetic energy of the column and work of the supply pressure behind it go into the compression of the gas.",
)


def _gas_work(ratio: float, n: float) -> float:
    # Work to compress the gas to `ratio` times its pressure, over pressure × volume at the start.
    if n - 1.0 < 1e-9:
        return math.log(ratio)
    return (ratio ** ((n - 1.0) / n) - 1.0) / (n - 1.0)


def _formula(v, ctx):
    patm, n = v["atmospheric_pressure"], v["polytropic_exponent"]
    p0, p1, p2 = (v[k] + patm for k in ("precharge_pressure", "working_pressure", "maximum_pressure"))
    if not p0 <= p1 < p2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressures must rise from precharge over working to maximum pressure.",
            hint="The precharge lies a little below the working pressure, the maximum is what the line may see.",
        )
    area = math.pi * v["bore"] ** 2 / 4e6
    velocity = v["flow"] / 6e4 / area
    mass = v["density"] * area * v["length"]
    energy = mass * velocity**2 / 2.0
    ratio = p2 / p1
    work = _gas_work(ratio, n)
    supply = 1.0 - ratio ** (-1.0 / n)
    to_precharge = (p1 / p0) ** (1.0 / n)
    gas = energy / (1e5 * p1 * (work - supply))  # m³ at the working pressure
    return {
        "accumulator_volume": 1000.0 * gas * to_precharge,
        "volume_without_supply": 1000.0 * energy / (1e5 * p1 * work) * to_precharge,
        "oil_taken_up": 1000.0 * gas * supply,
        "kinetic_energy": energy,
        "oil_velocity": velocity,
        "oil_mass": mass,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator size to absorb the shock of a stopped oil flow",
        version="1.0.0",
        summary=(
            "Gas volume of the accumulator that brings a moving oil column to rest without the pressure rising "
            "above a limit, when a valve shuts at once at the end of a long line."
        ),
        keywords=(
            "shock absorber accumulator",
            "pressure shock",
            "oil hammer accumulator",
            "surge accumulator",
            "valve closing shock",
            "蓄能器吸收冲击",
            "缓冲蓄能器",
            "冲击吸收",
            "水锤蓄能器",
        ),
        inputs=(
            positive("length", "Length of the line whose oil is stopped.", "m", "l"),
            positive("bore", "Inside diameter of the line.", "mm", "d"),
            positive("flow", "Flow before the valve shuts.", "L/min", "Q"),
            pressure("working_pressure", "Gauge pressure in the line before the valve shuts.", "p_1"),
            pressure("maximum_pressure", "Highest gauge pressure allowed at the valve.", "p_2"),
            PRECHARGE,
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            Param(
                "polytropic_exponent",
                "Exponent of the gas: 1.4 for a sudden change.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="a shock is over in a fraction of a second",
                hard_min=1.0,
                hard_max=2.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output(
                "accumulator_volume",
                "Gas volume the accumulator must have, with the supply pressure still behind the oil.",
                "L",
                "V_0",
            ),
            Output("volume_without_supply", "Gas volume if only the motion energy of the oil counts.", "L", "V_E"),
            Output("oil_taken_up", "Oil that flows into the accumulator.", "L", "ΔV"),
            Output("kinetic_energy", "Motion energy of the oil column.", "J", "E"),
            Output("oil_velocity", "Speed of the oil before the valve shuts.", "m/s", "v"),
            Output("oil_mass", "Mass of the oil column.", "kg", "m"),
        ),
        formulas=(
            "A = π·d²/4, v = Q/A, m = ρ·A·l",
            "E = m·v²/2",
            "r = (p_2 + p_atm)/(p_1 + p_atm)",
            "w = [r^((n − 1)/n) − 1]/(n − 1)",
            "V_1 = E/{(p_1 + p_atm)·[w − (1 − r^(−1/n))]}",
            "V_0 = V_1·[(p_1 + p_atm)/(p_0 + p_atm)]^(1/n)",
            "V_E = E/[(p_1 + p_atm)·w]·[(p_1 + p_atm)/(p_0 + p_atm)]^(1/n)",
            "ΔV = V_1·(1 − r^(−1/n))",
        ),
        assumptions=(
            ("The accumulator sits right at the valve, and the valve shuts at once."),
            ("The supply holds the working pressure at the other end while the oil comes to rest."),
            ("No friction in the line: the real peak is lower."),
        ),
        limitations=(
            ("V_E leaves out the work of the supply pressure and comes out too small when the pump keeps pushing."),
            ("The stub and the oil port of the accumulator must let the full flow in; a long stub spoils the effect."),
            ("Without an accumulator use mechanical/F-8201 for the pressure peak."),
        ),
        sources=(SHOCK,),
        related=(
            "mechanical/F-8201",
            "mechanical/F-6102",
            "mechanical/F-8203",
            "mechanical/F-1413",
        ),
        formula=_formula,
    )
)
