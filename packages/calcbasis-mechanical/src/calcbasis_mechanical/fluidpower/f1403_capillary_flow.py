"""mechanical/F-1403 — laminar oil flow through a long narrow bore."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import exactly_one, pressure
from ._oil import AALTO_FLOW, DENSITY, LAMINAR_RE_MAX, NPTEL_FILM, VISCOSITY, bore_reynolds, positive

CALC_ID = "mechanical/F-1403"


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("pressure_difference", "flow"), "Give the pressure difference to get the flow, or the flow."
    )
    d, length, mu = v["bore"], v["length"], v["dynamic_viscosity"]
    # Q [L/min] per bar
    conductance = 6e3 * math.pi * d**4 / (128.0 * mu * length)
    if given == "flow":
        q, dp = v["flow"], v["flow"] / conductance
    else:
        dp = v["pressure_difference"]
        q = conductance * dp
    reynolds = bore_reynolds(q, d, v["density"], mu)
    if reynolds > LAMINAR_RE_MAX:
        ctx.warn(
            "flow_not_laminar",
            f"The Reynolds number {reynolds:.0f} is above {LAMINAR_RE_MAX:.0f}; the flow is not laminar and the "
            "result does not hold. The real pressure drop is higher.",
        )
    return {
        "flow_rate": q,
        "pressure_drop": dp,
        "mean_velocity": q / 6e4 / (math.pi * d**2 / 4e6),
        "reynolds_number": reynolds,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Laminar oil flow through a long narrow bore (capillary)",
        version="1.0.0",
        summary=(
            "Hagen-Poiseuille flow of oil through a capillary, drilling or pilot line: Q = π·d⁴·Δp/(128·μ·L), or "
            "the pressure drop for a given flow. The flow follows the viscosity, so it changes with the oil "
            "temperature. The Reynolds number is checked."
        ),
        keywords=(
            "capillary",
            "Hagen-Poiseuille",
            "laminar flow",
            "laminar restrictor",
            "pilot line",
            "drilling",
            "细长孔",
            "毛细管",
            "层流",
            "先导管路",
        ),
        inputs=(
            positive("bore", "Inside diameter of the bore.", "mm", "d"),
            positive("length", "Length of the bore.", "mm", "L"),
            VISCOSITY,
            DENSITY,
            pressure("pressure_difference", "Pressure difference. Give this or the flow.", "Δp", required=False),
            positive("flow", "Flow. Give this or the pressure difference.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("flow_rate", "Flow through the bore.", "L/min", "Q"),
            Output("pressure_drop", "Pressure drop over the length.", "bar", "Δp"),
            Output("mean_velocity", "Mean velocity in the bore.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number.", "1", "Re"),
        ),
        formulas=(
            "Q = π·d⁴·Δp/(128·μ·L)",
            "Δp = 128·μ·L·Q/(π·d⁴)",
            "v = 4·Q/(π·d²)",
            "Re = ρ·v·d/μ",
        ),
        assumptions=("Fully developed laminar flow at a constant viscosity.",),
        limitations=(
            "The loss at the inlet and outlet is left out; it matters when the bore is short.",
            "Heating of the oil along the bore, which lowers its viscosity, is not followed.",
        ),
        sources=(NPTEL_FILM, AALTO_FLOW),
        related=("mechanical/F-1401", "mechanical/F-1405", "mechanical/F-1406"),
        formula=_formula,
    )
)
