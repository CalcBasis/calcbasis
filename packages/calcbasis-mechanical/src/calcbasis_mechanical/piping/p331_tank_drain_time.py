"""mechanical/P-331 — time to drain a vertical tank by gravity through a pipe or nozzle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-331"
G = 9.80665

BERNOULLI = Source(
    title="Quasi-steady gravity draining: energy equation integrated over the falling level",
    license_status="own_derivation",
    note="At each instant the head H above the outlet is used up by the outlet velocity head and the losses, "
    "H = (1 + K)·v²/(2g). With −A_t·dH/dt = a·v and constant K this integrates to "
    "t = (2·A_t/a)·√((1+K)/(2g))·(√H₁ − √H₂). With K = 0 it is Torricelli's result; a sharp-edged orifice "
    "with discharge coefficient C_d corresponds to K = 1/C_d² − 1.",
)


def _formula(v, ctx):
    d_tank = v["tank_diameter"]
    d = v["inside_diameter"] * 1e-3
    k = v["resistance_coefficient"]
    drop = v["outlet_drop"]
    h1 = v["initial_level"] + drop
    h2 = v["final_level"] + drop
    if v["final_level"] >= v["initial_level"]:
        raise CalcError(
            "invalid_value",
            "The final level must be below the initial level.",
            hint="Give both levels as height of liquid above the tank outlet nozzle, initial above final.",
        )
    if d >= d_tank:
        raise CalcError(
            "out_of_scope",
            "The outlet is as large as the tank; the quasi-steady model needs a tank much wider than its outlet.",
            hint="Check the units: the tank diameter is in m and the outlet bore in mm.",
        )
    area_tank = math.pi / 4.0 * d_tank**2
    area = math.pi / 4.0 * d**2
    factor = math.sqrt(2.0 * G / (1.0 + k))
    time = 2.0 * area_tank / (area * factor) * (math.sqrt(h1) - math.sqrt(h2))
    v1 = factor * math.sqrt(h1)
    v2 = factor * math.sqrt(h2)
    if (d / d_tank) ** 2 > 0.05:
        ctx.warn(
            "outlet_large_for_tank",
            "The outlet area is more than 5 % of the tank area. The velocity of the falling surface is then no "
            "longer negligible and the real time is somewhat longer than calculated.",
        )
    if h2 < 2.0 * d:
        ctx.warn(
            "low_final_head",
            "The final head is less than two outlet diameters. Near the end a vortex forms, air is drawn in "
            "and the outlet no longer runs full, so the last part of the draining takes longer than calculated.",
        )
    return {
        "drain_time": time / 60.0,
        "initial_flow": v1 * area * 3600.0,
        "final_flow": v2 * area * 3600.0,
        "initial_velocity": v1,
        "drained_volume": area_tank * (h1 - h2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tank drain time through a pipe",
        version="1.0.0",
        summary=(
            "Time for a vertical tank of constant cross-section to drain by gravity from one level to another "
            "through an outlet pipe or nozzle with a given total resistance coefficient: "
            "t = (2·A_t/a)·√((1+K)/(2g))·(√H₁ − √H₂), with H measured from the liquid surface to the pipe outlet."
        ),
        keywords=(
            "tank drain time",
            "time to empty tank",
            "gravity draining through pipe",
            "Torricelli efflux time",
            "vessel emptying time",
            "容器排空时间",
            "储罐放空时间",
            "重力排液",
        ),
        inputs=(
            Param(
                "tank_diameter",
                "Inside diameter of the vertical cylindrical tank. For another constant cross-section give the "
                "diameter of the circle with the same area.",
                unit="m",
                symbol="D_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DIAMETER,
            Param(
                "initial_level",
                "Liquid level above the tank outlet nozzle at the start.",
                unit="m",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_level",
                "Liquid level above the tank outlet nozzle at the end; 0 drains the tank to the nozzle.",
                unit="m",
                symbol="h_2",
                hard_min=0.0,
            ),
            Param(
                "resistance_coefficient",
                "Sum of the loss coefficients of the drain line on its own bore: entrance, valves and fittings, "
                "and pipe friction f·L/d (mechanical/P-320 gives the total). Do not include the outlet velocity "
                "head; it is added here. Use 1/C_d² − 1 for a plain orifice or nozzle (1.69 for C_d = 0.61). "
                "No default.",
                symbol="K",
                hard_min=0.0,
            ),
            Param(
                "outlet_drop",
                "Vertical distance from the tank outlet nozzle down to the open end of the drain pipe, or to "
                "the liquid surface it discharges under.",
                unit="m",
                symbol="z",
                default=0.0,
                default_reason="a drain that discharges at the level of the tank nozzle",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("drain_time", "Time to fall from the initial to the final level.", "min", "t"),
            Output("initial_flow", "Flow at the start.", "m**3/h", "Q_1"),
            Output("final_flow", "Flow at the end.", "m**3/h", "Q_2"),
            Output("initial_velocity", "Velocity in the outlet at the start.", "m/s", "v_1", intermediate=True),
            Output("drained_volume", "Volume drained.", "m**3", "V", intermediate=True),
        ),
        formulas=(
            "H = h + z",
            "v = √(2·g·H/(1 + K))",
            "t = (2·A_t/a)·√((1 + K)/(2·g))·(√H₁ − √H₂)",
            "A_t = π·D_t²/4, a = π·d²/4",
        ),
        assumptions=(
            "The tank has a constant horizontal cross-section and is much wider than the outlet.",
            "The pressure above the liquid equals the pressure at the pipe outlet (vented tank, open discharge).",
            "The resistance coefficient is constant: turbulent flow with a friction factor that does not change "
            "as the flow falls.",
            "The drain line runs full throughout.",
        ),
        limitations=(
            "Horizontal cylinders, spheres and cones have a changing cross-section and need their own integral.",
            "With a long drop below the tank the line may not stay full (see mechanical/P-330); the head then "
            "available is less than assumed.",
            "At low flow the friction factor rises and laminar flow may set in, so the end of the draining is "
            "slower than calculated.",
            "A closed tank drawing a vacuum, or one under gas pressure, is not covered.",
        ),
        sources=(BERNOULLI,),
        related=("mechanical/P-335", "mechanical/P-320", "mechanical/P-330"),
        formula=_formula,
    )
)
