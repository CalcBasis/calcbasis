"""mechanical/F-5003 — pressure drop of a hydraulic line."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._lines import (
    ESPOSITO_FRICTION,
    FITTINGS,
    IOWA_BLASIUS,
    KINEMATIC_VISCOSITY,
    LINE_BORE,
    LINE_FLOW,
    PURDUE_LOSSES,
    line_length,
    line_loss,
)
from ._oil import DENSITY

CALC_ID = "mechanical/F-5003"


def _formula(v, ctx):
    loss = line_loss(v, ctx)
    total = loss["friction"] + loss["fittings"]
    return {
        "pressure_drop": total,
        "friction_pressure_drop": loss["friction"],
        "fittings_pressure_drop": loss["fittings"],
        "power_loss": total * v["flow"] / 600.0,
        "velocity": loss["velocity"],
        "reynolds_number": loss["reynolds_number"],
        "friction_factor": loss["friction_factor"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic line loss with fittings",
        version="1.0.0",
        summary=(
            "Pressure loss of oil in a smooth pipe or hose with its fittings, from the kinematic viscosity: 64/Re in "
            "laminar and Blasius in turbulent flow. Also the power that turns into heat in the line."
        ),
        keywords=(
            "hydraulic line loss",
            "hose pressure loss",
            "oil pipe friction",
            "laminar flow",
            "Reynolds number",
            "Blasius",
            "fittings loss",
            "液压管路压降",
            "油管压力损失",
            "沿程损失",
            "局部损失",
            "软管压降",
        ),
        inputs=(
            LINE_FLOW,
            LINE_BORE,
            line_length("Length of the line."),
            KINEMATIC_VISCOSITY,
            DENSITY,
            FITTINGS,
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop of the line.", "bar", "Δp"),
            Output("friction_pressure_drop", "Share of the straight line.", "bar", "Δp_f"),
            Output("fittings_pressure_drop", "Share of the fittings.", "bar", "Δp_K"),
            Output("power_loss", "Power lost as heat.", "kW", "P"),
            Output("velocity", "Mean velocity in the line.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number.", "1", "Re", True),
            Output("friction_factor", "Friction factor.", "1", "λ", True),
        ),
        formulas=(
            "v = 4·Q/(π·d²)",
            "Re = v·d/ν",
            "λ = 64/Re for Re ≤ 2300, 0.316/Re^0.25 above",
            "Δp_f = λ·(L/d)·ρ·v²/2, Δp_K = ΣK·ρ·v²/2",
            "Δp = Δp_f + Δp_K",
            "P = Δp·Q",
        ),
        assumptions=("Round, smooth, full line with steady flow and one viscosity over the length.",),
        limitations=(
            "A height difference is not included; it matters mainly in suction lines, see mechanical/F-2007.",
            "In laminar flow the loss coefficients of fittings are higher than the usual tables, which hold for "
            "turbulent flow.",
        ),
        sources=(ESPOSITO_FRICTION, PURDUE_LOSSES, IOWA_BLASIUS),
        related=("mechanical/F-5002", "mechanical/F-1103", "mechanical/P-304"),
        formula=_formula,
    )
)
