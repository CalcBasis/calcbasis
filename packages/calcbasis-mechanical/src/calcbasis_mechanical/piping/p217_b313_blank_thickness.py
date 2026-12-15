"""mechanical/P-217 — ASME B31.3 thickness of blanks (spades, spectacle blinds)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWABLE, ALLOWANCES, PRESSURE, QUALITY, WELD_REDUCTION

CALC_ID = "mechanical/P-217"

B313_BLANK = Source(
    title="ASME B31.3, Process Piping, para. 304.5.3, blanks",
    license_status="method_cited",
    note="t_m = d_g·√(3·P/(16·S·E·W)) + c, with d_g the inside diameter of the gasket for raised or flat face "
    "flanges, or the gasket pitch diameter for ring joint and fully retained gasketed flanges. Restated from "
    "general knowledge of the code, not read against the current edition.",
)


def _formula(v, ctx):
    t = v["gasket_diameter"] * math.sqrt(
        3.0 * v["design_pressure"] / (16.0 * v["allowable_stress"] * v["quality_factor"] * v["weld_strength_reduction"])
    )
    c = v["allowances"]
    ctx.warn(
        "allowance_both_sides",
        "A blank exposed to the fluid on both sides corrodes on both: make sure the allowance c covers both faces.",
    )
    return {"minimum_required_thickness": t + c, "pressure_design_thickness": t}


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 thickness of blanks and spectacle blinds",
        version="1.0.0",
        summary=(
            "Minimum thickness of a blank (spade, line blind, the solid half of a spectacle blind) clamped "
            "between flanges, by ASME B31.3 para. 304.5.3: t_m = d_g·√(3·P/(16·S·E·W)) + c, with d_g the gasket "
            "inside diameter for raised or flat face flanges or the gasket pitch diameter for ring joints."
        ),
        keywords=(
            "blank thickness",
            "spectacle blind",
            "spade",
            "line blind",
            "paddle blind",
            "B31.3 304.5.3",
            "盲板厚度",
            "8 字盲板",
            "插板",
        ),
        inputs=(
            PRESSURE,
            Param(
                "gasket_diameter",
                "d_g: inside diameter of the gasket for raised or flat face flanges; pitch diameter of the "
                "gasket for ring joint and fully retained gasketed flanges.",
                unit="mm",
                symbol="d_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            WELD_REDUCTION,
        ),
        outputs=(
            Output("minimum_required_thickness", "Minimum required thickness including allowances.", "mm", "t_m"),
            Output("pressure_design_thickness", "Pressure design thickness.", "mm", "t", intermediate=True),
        ),
        formulas=(
            "t = d_g·√(3·P/(16·S·E·W))",
            "t_m = t + c",
        ),
        assumptions=(
            "Flat circular plate held between flanges, uniformly loaded by the design pressure on one side.",
            "E is 1.0 for a blank cut from seamless plate; a welded blank takes the factor of its weld.",
        ),
        limitations=(
            "Does not size the handle, the web of a spectacle blind or the ring spacer, and does not check the "
            "flange bolting or gasket seating.",
            "Standard line blinds to ASME B16.48 have tabulated thicknesses, which take precedence where "
            "that standard is specified.",
            "Equation restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_BLANK,),
        related=("mechanical/P-201", "mechanical/P-227"),
        formula=_formula,
    )
)
