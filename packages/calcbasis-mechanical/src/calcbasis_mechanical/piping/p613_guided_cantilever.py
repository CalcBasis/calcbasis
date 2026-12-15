"""mechanical/P-613 — guided cantilever method: leg length to absorb a displacement."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER, section

CALC_ID = "mechanical/P-613"

GUIDED_CANTILEVER = Source(
    title="Guided cantilever method (M. W. Kellogg, Design of Piping Systems) from beam theory",
    license_status="method_cited",
    note="A leg fixed at one end and guided (no rotation) at the other, displaced sideways by δ: "
    "M = 6·E·I·δ/L², F = 12·E·I·δ/L³, bending stress S = 3·E·D·δ/L². Setting S to the allowable range gives the "
    "leg length L = √(3·E·D·δ/S_A).",
)

DISPLACEMENT = Param(
    "displacement",
    "Displacement the leg must absorb, perpendicular to the leg (the expansion of the adjacent run, mechanical/P-601).",
    unit="mm",
    symbol="δ",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ALLOWABLE_RANGE = Param(
    "allowable_stress_range",
    "Allowable displacement stress range S_A (mechanical/P-604). No default.",
    unit="MPa",
    symbol="S_A",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def required_leg(e_gpa: float, od: float, delta: float, allow: float) -> float:
    """Leg length in m for outside diameter and displacement in mm."""
    return math.sqrt(3.0 * e_gpa * 1e3 * od * delta / allow) / 1e3


def _formula(v, ctx):
    e, od, delta = v["elastic_modulus"], v["outside_diameter"], v["displacement"]
    out = {"required_leg_length": required_leg(e, od, delta, v["allowable_stress_range"])}
    leg = v["leg_length"]
    if leg is not None:
        stress = 3.0 * e * 1e3 * od * delta / (leg * 1e3) ** 2
        out["bending_stress"] = stress
        out["stress_ratio"] = stress / v["allowable_stress_range"]
        if stress > v["allowable_stress_range"]:
            ctx.warn(
                "leg_too_short",
                f"The stress in the given leg ({stress:.0f} MPa) exceeds S_A "
                f"({v['allowable_stress_range']:.0f} MPa); the leg must be at least "
                f"{out['required_leg_length']:.2f} m.",
            )
    wall = v["wall_thickness"]
    if wall is not None:
        length = (leg if leg is not None else out["required_leg_length"]) * 1e3
        inertia = section(od, wall, CALC_ID)["inertia"]
        out["end_force"] = 12.0 * e * 1e3 * inertia * delta / length**3 / 1e3
        out["end_moment"] = 6.0 * e * 1e3 * inertia * delta / length**2 / 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Guided cantilever method: leg length for a displacement",
        version="1.0.0",
        summary=(
            "Length of pipe leg needed to absorb a sideways displacement by bending, by the guided cantilever "
            "method, L = √(3·E·D·δ/S_A), or the bending stress in a leg of given length, S = 3·E·D·δ/L². With "
            "the wall thickness it also gives the force and moment at the ends of the leg."
        ),
        keywords=(
            "guided cantilever method",
            "expansion leg length",
            "pipe offset for expansion",
            "L-bend flexibility",
            "导向悬臂法",
            "管腿长度",
            "自然补偿",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            DISPLACEMENT,
            ELASTIC_MODULUS,
            ALLOWABLE_RANGE,
            Param(
                "leg_length",
                "Length of an existing or proposed leg, to get its stress. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness, to get the end force and moment. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_leg_length", "Shortest leg that keeps the stress range at S_A.", "m", "L_req"),
            Output("bending_stress", "Stress range in the given leg.", "MPa", "S"),
            Output("stress_ratio", "Stress in the given leg over S_A.", "1"),
            Output("end_force", "Lateral force at each end of the leg (given leg, or the required one).", "kN", "F"),
            Output("end_moment", "Moment at each end of the leg.", "kN*m", "M"),
        ),
        formulas=(
            "L_req = √(3·E·D·δ/S_A)",
            "S = 3·E·D·δ/L²",
            "F = 12·E·I·δ/L³",
            "M = 6·E·I·δ/L²",
        ),
        assumptions=(
            "The leg bends as a beam fixed against rotation at both ends; the adjacent runs are rigid.",
            "No stress intensification at the elbows and no flexibility of the elbows are counted.",
        ),
        limitations=(
            "A conservative hand method for layout: real systems share the displacement between legs and "
            "gain flexibility from elbows.",
            "Nozzle loads on equipment usually need a proper analysis even when the stress passes.",
        ),
        sources=(GUIDED_CANTILEVER,),
        related=("mechanical/P-601", "mechanical/P-604", "mechanical/P-614", "mechanical/P-612"),
        formula=_formula,
    )
)
