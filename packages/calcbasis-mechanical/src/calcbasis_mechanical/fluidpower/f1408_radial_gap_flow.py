"""mechanical/F-1408 — laminar oil flow through the gap between two round plates."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import pressure
from ._oil import DENSITY, VISCOSITY, positive

CALC_ID = "mechanical/F-1408"

RADIAL_FLOW = Source(
    title="Radial viscous flow between two parallel annular plates",
    publisher="arXiv:physics/0006067",
    license_status="method_cited",
    section="Equations 16 to 18",
    url="https://ar5iv.labs.arxiv.org/html/physics/0006067",
    note="Read for the velocity in the gap, from which the flow π·h³·Δp/(6·μ·ln(r_2/r_1)) follows, and for the number "
    "that must stay small for the inertia of the oil to be left out.",
)
FILM = Source(
    title="CalcBasis derivation: flow, pressure and force of a thin film between round plates",
    license_status="own_derivation",
    note="The lifting force is the integral of the logarithmic pressure over the plate.",
)


def _formula(v, ctx):
    r1, r2, h = v["inner_diameter"] / 2e3, v["outer_diameter"] / 2e3, v["gap"] / 1e6
    dp, mu = v["pressure_difference"] * 1e5, v["dynamic_viscosity"] / 1e3
    log = math.log(r2 / r1)
    flow = math.pi * h**3 * dp / (6.0 * mu * log)
    inertia = v["density"] * h**4 * dp / (144.0 * mu**2 * r1**2 * log)
    if inertia > 0.1:
        ctx.warn(
            "inertia_matters",
            f"The inertia number is {inertia:.2g}, not small against 1: the oil speeds along at the inner edge and the "
            "real flow is lower than this value.",
        )
    return {
        "flow": flow * 6e4,
        "film_force": math.pi * dp * (r2**2 - r1**2) / (2.0 * log),
        "power_loss": flow * dp,
        "inner_velocity": flow / (2.0 * math.pi * r1 * h),
        "inertia_number": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radial leakage between two round plates and the force of the oil film",
        version="1.0.0",
        summary=(
            "Laminar oil flow from a central recess outwards through the thin gap between two flat round faces, such as "
            "a slipper pad, a valve plate or a face seal, with the force that pushes the faces apart and the power "
            "lost."
        ),
        keywords=(
            "radial flow",
            "parallel discs",
            "face leakage",
            "slipper pad",
            "valve plate",
            "hydrostatic pad",
            "separating force",
            "平行圆盘缝隙",
            "径向缝隙流",
            "端面间隙",
            "滑靴",
            "配流盘",
            "撑开力",
        ),
        inputs=(
            positive("inner_diameter", "Diameter of the recess or hole in the middle.", "mm", "d_1"),
            positive("outer_diameter", "Outside diameter of the sealing face.", "mm", "d_2"),
            positive("gap", "Gap between the faces.", "um", "h"),
            pressure("pressure_difference", "Pressure in the middle over the pressure outside.", "Δp"),
            VISCOSITY,
            Param(
                "density",
                DENSITY.description,
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil; only for the check of the inertia",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        checks=(
            Check(
                "inner_smaller_than_outer",
                "hard",
                "The inner diameter must be smaller than the outer one.",
                lambda v: v["inner_diameter"] < v["outer_diameter"],
                hint="Check that the two diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("flow", "Leakage through the gap.", "L/min", "Q"),
            Output("film_force", "Force with which film and recess push the faces apart.", "N", "F"),
            Output("power_loss", "Power lost in the gap.", "W", "P"),
            Output("inner_velocity", "Mean velocity at the inner edge.", "m/s", "v_1"),
            Output("inertia_number", "Inertia over viscous effect; small against 1.", "1", "ε", intermediate=True),
        ),
        formulas=(
            "Q = π·h³·Δp/(6·μ·ln(d_2/d_1))",
            "F = π·Δp·(d_2² − d_1²)/(8·ln(d_2/d_1))",
            "P = Q·Δp",
            "v_1 = Q/(π·d_1·h)",
            "ε = ρ·h⁴·Δp/(36·μ²·d_1²·ln(d_2/d_1))",
        ),
        assumptions=("Flat, parallel faces that do not turn; laminar flow of constant viscosity.",),
        limitations=(
            "The flow grows with the third power of the gap; a tilt or a bent face changes it a lot.",
            "For a complete hydrostatic bearing, use the calculations for bearings.",
        ),
        sources=(RADIAL_FLOW, FILM),
        related=("mechanical/F-1405", "mechanical/F-1406", "mechanical/F-1403"),
        formula=_formula,
    )
)
