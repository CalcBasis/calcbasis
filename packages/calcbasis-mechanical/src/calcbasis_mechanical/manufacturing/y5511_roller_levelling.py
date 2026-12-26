"""mechanical/Y-5511 — roller levelling: depth of the rolls and force."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LEVELLER, one_of, scope_error

CALC_ID = "mechanical/Y-5511"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("plastic_share", "penetration"))
    pitch, thick, strength = v["roll_pitch"], v["thickness"], v["yield_strength"]
    limit = 1000.0 * v["elastic_modulus"] * thick / (2.0 * (1.0 - v["poisson_ratio"] ** 2) * strength)
    if given == "plastic_share":
        if v["plastic_share"] >= 1.0:
            raise scope_error(CALC_ID, "the middle of the sheet never yields in bending.", "Use a share below 1.")
        radius = limit * (1.0 - v["plastic_share"])
    else:
        radius = pitch**2 / (6.0 * v["penetration"])
    core = radius / limit
    plastic = strength * v["width"] * thick**2 / 4.0
    if core > 1.0 + 1e-9:
        moment = plastic * 2.0 / 3.0 / core
        ctx.warn("stays_elastic", "The sheet springs back fully: press the rolls deeper.")
    else:
        moment = plastic * (1.0 - min(core, 1.0) ** 2 / 3.0)
    if v["roll_diameter"] is not None and radius < 0.5 * (v["roll_diameter"] + thick) * (1.0 - 1e-9):
        ctx.warn("wraps_roll", "The sheet cannot bend tighter than the roll: take thinner rolls.")
    return {
        "penetration_result": pitch**2 / (6.0 * radius),
        "plastic_share_result": max(0.0, 1.0 - core),
        "bend_radius": radius,
        "yield_radius": limit,
        "roll_force": 4.0 * moment / pitch / 1000.0,
        "moment": moment / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Roller levelling: depth of the rolls and force",
        version="1.0.0",
        summary="How far the rolls of a leveller must press between each other to make a wanted share of the thickness yield, the curvature reached, and the force on a roll.",
        keywords=(
            "roller leveller",
            "levelling",
            "roll penetration",
            "plastic share",
            "校平",
            "矫直机",
            "压弯量",
            "压下量",
            "校平力",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the sheet.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roll_pitch",
                "Distance between two neighbouring rolls along the sheet.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the sheet.",
                unit="MPa",
                symbol="σ_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plastic_share",
                "Share of the thickness that yields. Give this or penetration.",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "penetration",
                "Height between a top roll and its neighbours past the point of touch.",
                unit="mm",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "roll_diameter",
                "Diameter of the rolls, to check whether the sheet touches them along an arc.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("penetration_result", "Depth of the rolls.", "mm", "δ_u"),
            Output("plastic_share_result", "Share of the thickness that yields.", "1", "s_u"),
            Output("bend_radius", "Smallest radius of the sheet.", "mm", "ρ"),
            Output("yield_radius", "Radius at which the surface just yields.", "mm", "ρ_y"),
            Output("roll_force", "Force on a middle roll.", "kN", "F"),
            Output("moment", "Bending moment at a roll.", "N*m", "M"),
        ),
        formulas=(
            "ρ_y = E·t/(2·(1 − ν²)·σ_y)",
            "s = 1 − ρ/ρ_y, 1/ρ = 6·δ/T²",
            "M = σ_y·b·t²/4·(1 − (1 − s)²/3)",
            "F = 4·M/T",
        ),
        assumptions=(
            "The rolls stand evenly and press to the same depth, and the bending moment changes in a straight line from roll to roll.",
            "The curvature follows the moment in a straight line; the sheet does not harden.",
        ),
        limitations=(
            "Once much of the sheet yields the bend gathers at the rolls, so the real curvature is larger than shown: take the depth as a starting value.",
            "The depth must fade out towards the exit, or the sheet leaves the machine curved.",
        ),
        sources=(LEVELLER,),
        related=(
            "mechanical/Y-5510",
            "mechanical/Y-5101",
            "mechanical/Y-5501",
        ),
        formula=_formula,
    )
)
