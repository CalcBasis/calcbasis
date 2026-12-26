"""mechanical/Y-5502 — three-roll bending: forces and drive power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROLL_BALANCE, THREE_ROLL, scope_error

CALC_ID = "mechanical/Y-5502"


def _formula(v, ctx):
    thick, middle = v["thickness"], v["loaded_radius"] + 0.5 * v["thickness"]
    if v["roll_spacing"] <= v["side_roll"]:
        raise scope_error(CALC_ID, "the side rolls touch each other.", "The spacing is between their axes.")
    sine = 0.5 * v["roll_spacing"] / (v["loaded_radius"] + thick + 0.5 * v["side_roll"])
    if sine >= 1.0:
        raise scope_error(CALC_ID, "the plate falls through between the side rolls.", "Set the side rolls closer.")
    moment = v["width_factor"] * v["flow_stress"] * v["width"] * thick**2 / 4.0
    side = moment / (middle * sine)
    top = 2.0 * side * math.sqrt(1.0 - sine**2)
    pull = moment / middle + v["bearing_friction"] * (top + 2.0 * side)
    if v["width"] < 8.0 * thick and v["width_factor"] > 1.0:
        ctx.warn("narrow_plate", "The plate is narrower than 8 times its thickness: a width factor of 1 fits better.")
    out = {
        "moment": moment / 1.0e6,
        "side_force": side / 1000.0,
        "top_force": top / 1000.0,
        "contact_angle": math.degrees(math.asin(sine)),
        "pull": pull / 1000.0,
    }
    if v["rolling_speed"] is not None:
        out["power"] = pull * v["rolling_speed"] / 60.0 / v["efficiency"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Three-roll bending: forces and drive power",
        version="1.0.0",
        summary="Load on the top roll and the side rolls of a symmetrical three-roll machine and the power to drive the plate through, from the plastic moment.",
        keywords=(
            "plate rolling force",
            "roll bending force",
            "three-roll bending",
            "drive power",
            "卷板力",
            "卷板机功率",
            "三辊卷板",
            "弯曲力",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of the plate along the rolls.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_stress",
                "Flow stress of the plate: yield strength with an allowance for hardening.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loaded_radius",
                "Inside radius between the rolls.",
                unit="mm",
                symbol="R_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_roll",
                "Diameter of the two side rolls.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_spacing",
                "Distance between the axes of the side rolls.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_factor",
                "Factor for a wide plate that cannot shrink across: 2/√3, for a narrow bar 1.",
                symbol="k_w",
                required=False,
                default=1.1547005383792517,
                default_reason="wide plate, 2/√3",
                hard_max=1.2,
                hard_min=1.0,
            ),
            Param(
                "rolling_speed",
                "Speed of the plate.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_friction",
                "Friction in the roll bearings times journal diameter over roll diameter.",
                symbol="μ_b",
                required=False,
                default=0.0,
                default_reason="losses are in the efficiency",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                default=0.8,
                default_reason="gears and couplings",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment", "Plastic moment of the plate.", "kN*m", "M"),
            Output("side_force", "Load on each side roll.", "kN", "N"),
            Output("top_force", "Load on the top roll.", "kN", "F"),
            Output("contact_angle", "Angle between the vertical and the line to a side roll.", "deg", "θ"),
            Output("pull", "Resistance of the plate against being driven through.", "kN", "T"),
            Output("power", "Power of the drive.", "kW", "P"),
        ),
        formulas=(
            "M = k_w·σ_f·b·t²/4",
            "sin θ = L/(2·(R_1 + t + D_s/2))",
            "N = M/((R_1 + t/2)·sin θ), F = 2·N·cos θ",
            "T = M/(R_1 + t/2) + μ_b·(F + 2·N), P = T·v/η",
        ),
        assumptions=(
            "The whole section under the top roll yields and the plate forms one arc between the side rolls.",
            "The side rolls push along the line from the centre of the arc, without friction.",
            "The plate is bent from flat to the radius in one pass.",
        ),
        limitations=(
            "The source uses the yield strength without a width factor; its finite element forces are higher at small travel.",
            "In several passes only the change of curvature costs work, so the power is on the safe side.",
            "Slip between rolls and plate is not checked: the drive needs friction of at least the pull over the loads of the driven rolls.",
        ),
        sources=(
            THREE_ROLL,
            ROLL_BALANCE,
        ),
        related=(
            "mechanical/Y-5501",
            "mechanical/Y-5101",
            "mechanical/Y-5506",
        ),
        formula=_formula,
    )
)
