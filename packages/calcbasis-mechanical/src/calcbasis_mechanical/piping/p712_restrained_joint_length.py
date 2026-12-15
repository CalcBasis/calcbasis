"""mechanical/P-712 — length of restrained (welded or harnessed) joints that holds a thrust by soil friction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p713_buried_pipe_soil_load import COVER_DEPTH, OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-712"

FRICTION_BALANCE = Source(
    title="Force balance of a buried pipe leg held by soil friction",
    license_status="own_derivation",
    note="Along each leg of a horizontal bend the unbalanced pressure force is P·A·(1 − cos Δ); at a dead end, "
    "closed valve or tee branch it is P·A. Friction on the leg per unit length is μ times the normal forces: "
    "the soil prism on top, an equal reaction below, the pipe and its contents, μ·(2·W_e + W_p + W_w), with "
    "W_e = γ·H·D. The restrained length is the force divided by this resistance.",
)
AWWA_M11_RESTRAINT = Source(
    title="AWWA Manual M11, Steel Pipe: A Guide for Design and Installation, thrust restraint chapter",
    license_status="method_cited",
    note="The manual gives the same expression, L = P·A·(1 − cos Δ)/(μ·(2·W_e + W_p + W_w)), for horizontal "
    "bends. Not checked against the manual: no readable public copy was found, and the expression is quoted "
    "from memory of its fourth edition. Friction coefficients for coated pipe against soil come from the "
    "manual or from tests, so μ is an input without a default.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    pressure_force = v["internal_pressure"] * 1e3 * area
    kind = v["fitting"]
    if kind == "bend":
        angle = v["bend_angle"]
        if angle is None:
            raise CalcError("missing_input", "Give bend_angle for a bend.", hint="The deflection angle in degrees.")
        delta = math.radians(angle)
        force = pressure_force * (1.0 - math.cos(delta))
        resultant = 2.0 * pressure_force * math.sin(delta / 2.0)
    else:
        force = resultant = pressure_force
    earth = v["soil_unit_weight"] * 1e3 * v["cover_depth"] * d
    resistance = v["friction_coefficient"] * (2.0 * earth + v["pipe_weight"] * 1e3 + v["contents_weight"] * 1e3)
    return {
        "restrained_length": force / resistance,
        "thrust_along_leg": force / 1e3,
        "friction_resistance": resistance / 1e3,
        "resultant_thrust": resultant / 1e3,
        "earth_load": earth / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Restrained joint length",
        version="1.0.0",
        summary=(
            "Length of pipe with welded or harnessed joints needed on each side of a horizontal bend, or "
            "behind a dead end, valve or tee, so that soil friction carries the pressure thrust without a "
            "thrust block."
        ),
        keywords=(
            "restrained joint length",
            "thrust restraint",
            "tied joints",
            "AWWA M11 restrained length",
            "buried bend thrust friction",
            "harnessed joints",
            "约束接头长度",
            "止推约束长度",
            "埋地弯头推力",
            "无止推墩",
        ),
        inputs=(
            Param(
                "fitting",
                "bend (horizontal bend: the length applies to each leg) or dead_end (dead end, closed valve, "
                "tee branch or reducer-free end with the full thrust P·A). No default.",
                kind="choice",
                choices=("bend", "dead_end"),
            ),
            Param(
                "bend_angle",
                "Deflection angle of the bend. Needed for a bend.",
                unit="deg",
                symbol="Δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "internal_pressure",
                "Highest internal pressure, gauge: the test or surge pressure where it governs.",
                unit="kPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OUTSIDE_DIAMETER,
            COVER_DEPTH,
            Param(
                "soil_unit_weight",
                "Unit weight of the backfill above the pipe. Use the buoyant weight below the water table. No default.",
                unit="kN/m**3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=8.0,
                soft_max=23.0,
                range_reason="Backfill weighs about 16 to 21 kN/m³ dry or moist and 8 to 11 kN/m³ submerged.",
            ),
            Param(
                "pipe_weight",
                "Weight of the pipe with lining and coating, per unit length.",
                unit="kN/m",
                symbol="W_p",
                hard_min=0.0,
            ),
            Param(
                "contents_weight",
                "Weight of the fluid in the pipe per unit length; 0 if the line may be tested or stand empty "
                "under pressure with gas.",
                unit="kN/m",
                symbol="W_w",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Coefficient of friction between the pipe coating and the soil. No default.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.15,
                soft_max=0.6,
                range_reason="Values near 0.25 to 0.4 are usual; smooth tape or polyethylene coatings in wet "
                "clay are lower.",
            ),
        ),
        outputs=(
            Output("restrained_length", "Length to restrain on each leg, or behind the dead end.", "m", "L"),
            Output("thrust_along_leg", "Unbalanced force carried by one leg.", "kN", "F"),
            Output("friction_resistance", "Friction available per unit length of pipe.", "kN/m", "f"),
            Output("resultant_thrust", "Resultant thrust on the fitting.", "kN", "T", intermediate=True),
            Output("earth_load", "Weight of the soil prism per unit length.", "kN/m", "W_e", intermediate=True),
        ),
        formulas=(
            "A = π·D²/4, W_e = γ·H·D",
            "F = P·A·(1 − cos Δ) for a bend, F = P·A for a dead end",
            "f = μ·(2·W_e + W_p + W_w)",
            "L = F/f",
            "T = 2·P·A·sin(Δ/2)",
        ),
        assumptions=(
            "The area is that of the joint outside diameter, where the pressure thrust acts.",
            "Only friction along the restrained legs resists the thrust; passive soil pressure against the "
            "bend and the legs is neglected.",
            "Uniform cover and soil over the restrained length, with the trench backfilled before pressure is applied.",
        ),
        limitations=(
            "Horizontal bends only. Vertical bends, especially downward ones that lift the pipe, need the "
            "weight components treated separately.",
            "The restrained joints and the pipe wall must also carry the axial force; that is not checked.",
            "Apply the design factor of the project to the length; none is included here.",
        ),
        sources=(FRICTION_BALANCE, AWWA_M11_RESTRAINT),
        related=("mechanical/P-711", "mechanical/P-713", "mechanical/P-717", "mechanical/P-603"),
        formula=_formula,
    )
)
