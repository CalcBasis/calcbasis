"""mechanical/S-2101 — droplet settling in the gas space of a horizontal separator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    DRAG_CORRELATION,
    FLAGAN,
    GAS_DENSITY,
    GAS_FLOW,
    GAS_VISCOSITY,
    LIQUID_DENSITY,
    MECHANICS,
    diameter_for_velocity,
    liquid_heavier,
    positive,
    segment_area,
    terminal_velocity,
)

CALC_ID = "mechanical/S-2101"


def _formula(v, ctx):
    rho, mu = v["gas_density"], v["gas_viscosity"] / 1000.0
    liquid_heavier(CALC_ID, v["liquid_density"], rho)
    d, level = v["vessel_diameter"] / 1000.0, v["liquid_level"] / 1000.0
    if level >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid level must be below the top of the vessel.",
            hint="The level is measured from the lowest point inside the vessel.",
        )
    delta = v["liquid_density"] - rho
    area = math.pi * d**2 / 4.0 - segment_area(d, level)
    flow, length, height = v["gas_flow"] / 3600.0, v["settling_length"] / 1000.0, d - level
    speed = flow / area
    fall, _ = terminal_velocity(v["droplet_diameter"] * 1e-6, delta, rho, mu, CALC_ID)
    stay, drop = length / speed, height / fall
    smallest, _ = diameter_for_velocity(height / stay, delta, rho, mu, CALC_ID)
    if drop > stay * (1.0 + 1e-9):
        ctx.warn("droplets_escape", "Droplets of this size reach the outlet before they fall into the liquid.")
    return {
        "gas_area": area,
        "gas_velocity": speed,
        "settling_velocity": fall,
        "settling_time": drop,
        "gas_residence_time": stay,
        "time_ratio": stay / drop,
        "length_needed": 1000.0 * speed * drop,
        "smallest_droplet": smallest * 1e6,
        "maximum_gas_flow": 3600.0 * flow * stay / drop,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Droplet settling in the gas space of a horizontal separator",
        version="1.0.0",
        summary=(
            "Whether droplets of a chosen size fall from the top of a horizontal vessel into the liquid before "
            "the gas reaches the outlet. With the length needed, the smallest droplet caught and the highest gas "
            "flow."
        ),
        keywords=(
            "horizontal separator",
            "gas space settling",
            "droplet settling time",
            "horizontal knock-out drum",
            "flare knock-out drum",
            "卧式分离器",
            "气相空间",
            "液滴沉降时间",
            "卧式分液罐",
            "火炬分液罐",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            GAS_VISCOSITY,
            LIQUID_DENSITY,
            positive("droplet_diameter", "Droplets that have to settle.", "um", "d"),
            positive("vessel_diameter", "Inside diameter of the vessel.", "mm", "D"),
            Param(
                "liquid_level",
                "Highest liquid level, from the lowest point inside the vessel.",
                unit="mm",
                symbol="h_l",
                hard_min=0.0,
            ),
            positive("settling_length", "Length between the inlet and the gas outlet.", "mm", "L_s"),
        ),
        outputs=(
            Output(
                "time_ratio",
                "Time of the gas in the vessel over the fall time; above 1 the droplets settle.",
                "1",
                "S_t",
            ),
            Output("settling_time", "Time a droplet needs from the top to the liquid.", "s", "t_d"),
            Output("gas_residence_time", "Time the gas stays between inlet and outlet.", "s", "t_g"),
            Output("length_needed", "Length at which the droplets just settle.", "mm", "L_n"),
            Output("smallest_droplet", "Smallest droplet that still settles.", "um", "d_c"),
            Output("maximum_gas_flow", "Gas flow at which the droplets just settle.", "m**3/h", "Q_max"),
            Output("gas_velocity", "Velocity of the gas above the liquid.", "m/s", "v_g"),
            Output("settling_velocity", "Falling velocity of the droplet.", "m/s", "w"),
            Output("gas_area", "Cross-section of the gas space.", "m**2", "A_g"),
        ),
        formulas=(
            "A_g = π·D²/4 − A_seg(D, h_l), v_g = Q_g/A_g",
            "w = √[4·g·d·(ρ_l − ρ_g)/(3·C_D·ρ_g)], C_D as in mechanical/S-1001",
            "t_d = (D − h_l)/w, t_g = L_s/v_g, S_t = t_g/t_d",
            "L_n = v_g·t_d, Q_max = S_t·Q_g",
            "d_c: the droplet with w = (D − h_l)/t_g",
        ),
        assumptions=(
            ("The gas flows evenly through the space above the liquid and carries the droplets along while they fall."),
            ("The droplets start at the top of the vessel."),
        ),
        limitations=(
            ("Waves and droplets torn off the liquid surface by fast gas are not covered."),
            ("Emergency liquid that builds up during a release raises the level: use the highest level."),
        ),
        sources=(
            MECHANICS,
            DRAG_CORRELATION,
            FLAGAN,
        ),
        related=(
            "mechanical/S-1001",
            "mechanical/S-2102",
            "mechanical/S-1201",
            "mechanical/V-1012",
        ),
        formula=_formula,
    )
)
