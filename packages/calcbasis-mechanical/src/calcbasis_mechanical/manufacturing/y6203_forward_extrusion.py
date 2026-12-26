"""mechanical/Y-6203 — punch pressure in cold forward extrusion of rods."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FORWARD_WORK, scope_error

CALC_ID = "mechanical/Y-6203"


def _formula(v, ctx):
    billet, rod = v["billet_diameter"], v["rod_diameter"]
    if rod >= billet:
        raise scope_error(CALC_ID, "the rod is not thinner than the billet.", "rod_diameter must be the smaller one.")
    strain = 2.0 * math.log(billet / rod)
    cone = math.radians(v["half_angle"])
    unit = math.pi / 4.0 * billet**2 * v["mean_flow_stress"] / 1000.0
    ideal = unit * strain
    rubbing = ideal * 2.0 * v["die_friction"] / math.sin(2.0 * cone)
    shear = 2.0 / 3.0 * cone * unit
    wall = math.pi * billet * v["contact_length"] * v["container_friction"] * v["initial_flow_stress"] / 1000.0
    total = ideal + rubbing + shear + wall
    pressure = total * 1000.0 / (math.pi / 4.0 * billet**2)
    half = 3.0 * v["die_friction"] * strain
    out = {
        "strain": strain,
        "reduction": 100.0 * (1.0 - (rod / billet) ** 2),
        "ideal_force": ideal,
        "die_friction_force": rubbing,
        "shear_force": shear,
        "container_force": wall,
        "punch_force": total,
        "punch_pressure": pressure,
        "best_half_angle": math.degrees(0.5 * math.acos(1.0 / (half + math.hypot(1.0, half)))),
    }
    if v["pressure_limit"] is not None and pressure > v["pressure_limit"]:
        ctx.warn("punch_overloaded", "The pressure is above what the punch can carry: extrude in two steps.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Punch pressure in cold forward extrusion of rods",
        version="1.0.0",
        summary="Punch force and pressure when a solid rod is extruded forward through a conical die, split into ideal work, die friction, shear and container friction, with the best cone angle.",
        keywords=(
            "forward extrusion",
            "cold forging",
            "punch pressure",
            "cone angle",
            "Siebel",
            "正挤压",
            "冷挤压",
            "冷锻",
            "凸模压力",
            "锥角",
        ),
        inputs=(
            Param(
                "billet_diameter",
                "Diameter of the billet in the container.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rod_diameter",
                "Diameter of the extruded rod.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_angle",
                "Half angle of the die cone.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "contact_length",
                "Length of the billet in the container at the start.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "mean_flow_stress",
                "Mean flow stress in the die.",
                unit="MPa",
                symbol="k_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_flow_stress",
                "Flow stress of the billet before the die.",
                unit="MPa",
                symbol="k_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "die_friction",
                "Friction coefficient in the die.",
                symbol="μ_d",
                required=False,
                default=0.05,
                default_reason="phosphate and soap",
                hard_min=0.0,
            ),
            Param(
                "container_friction",
                "Friction coefficient in the container.",
                symbol="μ_c",
                required=False,
                default=0.05,
                default_reason="phosphate and soap",
                hard_min=0.0,
            ),
            Param(
                "pressure_limit",
                "Pressure that the punch can carry.",
                unit="MPa",
                symbol="p_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strain", "True strain of the reduction.", "1", "φ"),
            Output("reduction", "Reduction of the area.", "percent", "r"),
            Output("ideal_force", "Force for the ideal strain.", "kN", "F_i"),
            Output("die_friction_force", "Force for the friction in the die.", "kN", "F_d"),
            Output("shear_force", "Force for the shear at both ends of the cone.", "kN", "F_s"),
            Output("container_force", "Force for the friction in the container.", "kN", "F_c"),
            Output("punch_force", "Punch force at the start.", "kN", "F"),
            Output("punch_pressure", "Pressure on the punch.", "MPa", "p"),
            Output("best_half_angle", "Half angle with the lowest force.", "deg", "α_b"),
        ),
        formulas=(
            "φ = 2·ln(D/d)",
            "F_i = A·k_m·φ, F_d = F_i·2·μ_d/sin 2α",
            "F_s = (2/3)·α·A·k_m",
            "F_c = π·D·L·μ_c·k_0",
            "sin²(2·α_b) = 6·μ_d·φ·cos(2·α_b)",
        ),
        assumptions=(
            "The metal fills a conical die and flows out as a full rod.",
            "The pressure on the cone and on the container equals the flow stress there.",
        ),
        limitations=(
            "Hollow parts and square dies are not covered. For hot extrusion of long billets use mechanical/Y-6202.",
            "The flow stress of a cold metal rises much: take the mean over the strain.",
        ),
        sources=(FORWARD_WORK,),
        related=(
            "mechanical/Y-6201",
            "mechanical/Y-6204",
            "mechanical/Y-6206",
        ),
        formula=_formula,
    )
)
