"""mechanical/P-320 — total pressure drop of a single line: pipe friction, fittings and elevation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, MOODY
from .p304_darcy_weisbach import (
    DARCY_WEISBACH,
    DENSITY,
    DIAMETER,
    FLOW,
    FLOW_OUTPUTS,
    LENGTH,
    ROUGHNESS,
    VISCOSITY,
    straight_pipe,
    warn_rough,
)

CALC_ID = "mechanical/P-320"
G = 9.80665

ENERGY_BALANCE = Source(
    title="Mechanical energy balance (extended Bernoulli equation) for steady incompressible pipe flow",
    license_status="public_domain",
    note="p1 − p2 = ρ·g·(z2 − z1) + (f·L/d + ΣK)·ρ·v²/2 for a line of constant bore. Found in any fluid "
    "mechanics text.",
)


def _formula(v, ctx):
    flow = straight_pipe(
        v["inside_diameter"],
        v["volumetric_flow"] / 3600.0,
        v["density"],
        v["dynamic_viscosity"] * 1.0e-3,
        v["roughness"],
        v["method"],
        ctx,
    )
    warn_rough(flow["relative_roughness"], ctx)
    rho = v["density"]
    dyn = 0.5 * rho * flow["velocity"] ** 2
    pipe = flow["friction_factor"] * v["length"] / (v["inside_diameter"] * 1.0e-3) * dyn
    fittings = v["fittings_k"] * dyn
    static = rho * G * v["elevation_change"]
    total = pipe + fittings + static
    if total < 0.0:
        ctx.warn(
            "pressure_rises",
            "The outlet is far enough below the inlet that the static pressure rises along the line: the "
            "total pressure drop is negative.",
        )
    return {
        "total_pressure_drop": total * 1.0e-3,
        "pipe_friction_drop": pipe * 1.0e-3,
        "fittings_drop": fittings * 1.0e-3,
        "static_drop": static * 1.0e-3,
        "friction_head_loss": (pipe + fittings) / (rho * G),
        "total_head": total / (rho * G),
        "dynamic_pressure": dyn,
        "equivalent_k": flow["friction_factor"] * v["length"] / (v["inside_diameter"] * 1.0e-3) + v["fittings_k"],
        **flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Total pressure drop of a line (friction, fittings, elevation)",
        version="1.0.0",
        summary=(
            "Pressure difference between the inlet and outlet of a single line of constant bore carrying an "
            "incompressible fluid: straight-pipe friction by Darcy-Weisbach, fitting and valve losses from the "
            "sum of their resistance coefficients K, and the static head of the elevation change. Each part is "
            "returned separately, with the total as a pressure and as a head."
        ),
        keywords=(
            "system pressure drop",
            "total pressure drop",
            "line pressure loss",
            "Bernoulli",
            "mechanical energy balance",
            "minor losses",
            "static head",
            "total head",
            "管系总压降",
            "管路阻力",
            "局部阻力",
            "伯努利方程",
            "机械能衡算",
        ),
        inputs=(
            DIAMETER,
            LENGTH,
            FLOW,
            DENSITY,
            VISCOSITY,
            ROUGHNESS,
            Param(
                "fittings_k",
                "Sum of the resistance coefficients K of all fittings, valves, entrance and exit, each referred "
                "to the velocity in this pipe. Give 0 for a line with no fittings; there is no default.",
                symbol="ΣK",
                hard_min=0.0,
            ),
            Param(
                "elevation_change",
                "Height of the outlet above the inlet (negative if the outlet is lower). Give 0 for a level "
                "line; there is no default.",
                unit="m",
                symbol="Δz",
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("total_pressure_drop", "Inlet minus outlet static pressure.", "kPa", "Δp"),
            Output("pipe_friction_drop", "Straight-pipe friction part.", "kPa", "Δp_f"),
            Output("fittings_drop", "Fittings and valves part.", "kPa", "Δp_K"),
            Output("static_drop", "Elevation part, ρ·g·Δz.", "kPa", "Δp_z"),
            Output("total_head", "Total pressure drop as a head of the flowing fluid.", "m", "H"),
            *FLOW_OUTPUTS,
            Output("friction_head_loss", "Head lost to friction in pipe and fittings.", "m", intermediate=True),
            Output("dynamic_pressure", "ρ·v²/2.", "Pa", intermediate=True),
            Output("equivalent_k", "f·L/d + ΣK, the resistance coefficient of the whole line.", "1", intermediate=True),
        ),
        formulas=(
            "v = 4·Q/(π·d²)",
            "Δp_f = f·(L/d)·ρ·v²/2",
            "Δp_K = ΣK·ρ·v²/2",
            "Δp_z = ρ·g·Δz",
            "Δp = Δp_f + Δp_K + Δp_z",
            "H = Δp/(ρ·g)",
        ),
        assumptions=(
            "Steady, incompressible flow of a Newtonian fluid in a full pipe of one bore from inlet to outlet.",
            "Inlet and outlet velocities are equal, so there is no kinetic-energy term; discharge into a tank is "
            "covered by including an exit loss of K = 1 in ΣK.",
            "No pump or other work between the two points.",
        ),
        limitations=(
            "One bore only: for a line with several sizes run each section separately and add the results, "
            "with each K referred to the velocity of its own section.",
            "Not for gases with a large pressure drop, two-phase flow or flashing liquids.",
            "No check against vapour pressure at high points.",
        ),
        sources=(ENERGY_BALANCE, DARCY_WEISBACH, COLEBROOK, MOODY),
        related=("mechanical/P-304", "mechanical/P-303", "mechanical/P-302"),
        formula=_formula,
    )
)
