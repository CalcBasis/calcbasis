"""mechanical/Y-1105 — conversion of tool angles between systems."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_ANGLES, need, reject_unused

CALC_ID = "mechanical/Y-1105"


MACHINE = ("side_rake", "back_rake")
EDGE = ("orthogonal_rake", "inclination")


def _formula(v, ctx):
    sine, cosine = math.sin(math.radians(v["edge_angle"])), math.cos(math.radians(v["edge_angle"]))
    slope = {k: math.tan(math.radians(v[k])) for k in MACHINE + EDGE if v[k] is not None}
    if any(v[k] is not None for k in MACHINE):
        reject_unused(CALC_ID, v, EDGE, "a tool with side and back rake given")
        need(CALC_ID, v, MACHINE, "the conversion")
        side, back = slope["side_rake"], slope["back_rake"]
        across, along = side * sine + back * cosine, back * sine - side * cosine
    else:
        need(CALC_ID, v, EDGE, "the conversion")
        across, along = slope["orthogonal_rake"], slope["inclination"]
        side, back = across * sine - along * cosine, across * cosine + along * sine
    tilt = math.atan(along)
    out = {
        "side_rake_result": math.degrees(math.atan(side)),
        "back_rake_result": math.degrees(math.atan(back)),
        "orthogonal_rake_result": math.degrees(math.atan(across)),
        "inclination_result": math.degrees(tilt),
        "normal_rake": math.degrees(math.atan(across * math.cos(tilt))),
        "steepest_rake": math.degrees(math.atan(math.hypot(side, back))),
        "steepest_direction": math.degrees(math.atan2(back, side)) if side or back else 0.0,
    }
    if v["orthogonal_clearance"] is not None:
        steep = 1.0 / math.tan(math.radians(v["orthogonal_clearance"]))
        out["normal_clearance"] = math.degrees(math.atan2(1.0, steep * math.cos(tilt)))
        out["side_clearance"] = math.degrees(math.atan2(1.0, steep * sine - along * cosine))
        out["back_clearance"] = math.degrees(math.atan2(1.0, steep * cosine + along * sine))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of tool angles between systems",
        version="1.0.0",
        summary="Side and back rake turned into orthogonal rake and inclination of a single-point tool, or the other way, with the normal rake, the steepest rake and its direction, and the clearance angles.",
        keywords=(
            "tool angles",
            "side rake",
            "back rake",
            "orthogonal rake",
            "inclination angle",
            "normal rake",
            "刀具角度",
            "前角换算",
            "刃倾角",
            "正交前角",
            "法前角",
        ),
        inputs=(
            Param(
                "edge_angle",
                "Principal cutting edge angle: between the edge and the feed direction.",
                unit="deg",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "side_rake",
                "Side rake, in the plane of the feed. Give it with back_rake, or give orthogonal_rake with inclination.",
                unit="deg",
                symbol="γ_x",
                required=False,
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "back_rake",
                "Back rake, in the plane across the feed.",
                unit="deg",
                symbol="γ_y",
                required=False,
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "orthogonal_rake",
                "Rake in the plane at a right angle to the edge in plan view.",
                unit="deg",
                symbol="γ_o",
                required=False,
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "inclination",
                "Inclination of the cutting edge.",
                unit="deg",
                symbol="λ",
                required=False,
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "orthogonal_clearance",
                "Clearance in the orthogonal plane, to get the other clearances.",
                unit="deg",
                symbol="α_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("side_rake_result", "Side rake.", "deg", "γ_x"),
            Output("back_rake_result", "Back rake.", "deg", "γ_y"),
            Output("orthogonal_rake_result", "Orthogonal rake.", "deg", "γ_o"),
            Output("inclination_result", "Inclination of the edge.", "deg", "λ"),
            Output("normal_rake", "Rake in the plane normal to the edge.", "deg", "γ_n"),
            Output("steepest_rake", "Steepest slope of the rake face.", "deg", "γ_m"),
            Output(
                "steepest_direction",
                "Direction of the steepest slope, from the feed plane towards the plane across it.",
                "deg",
                "φ_m",
            ),
            Output("normal_clearance", "Clearance in the plane normal to the edge.", "deg", "α_n"),
            Output("side_clearance", "Clearance in the plane of the feed.", "deg", "α_x"),
            Output("back_clearance", "Clearance in the plane across the feed.", "deg", "α_y"),
        ),
        formulas=(
            "tan γ_o = tan γ_x·sin κ + tan γ_y·cos κ",
            "tan λ = −tan γ_x·cos κ + tan γ_y·sin κ",
            "tan γ_n = tan γ_o·cos λ",
            "tan² γ_m = tan² γ_x + tan² γ_y",
            "cot α_n = cot α_o·cos λ",
            "cot α_x = cot α_o·sin κ − tan λ·cos κ",
            "cot α_y = cot α_o·cos κ + tan λ·sin κ",
        ),
        assumptions=(
            "Positive angles tilt the rake face down away from the edge or the tip.",
            "Clearances above 90° mean that the flank leans over the plane of the feed or across it.",
        ),
        limitations=(
            "Angles of the tool in the hand; the feed and a tool set off centre change the angles at work.",
            "Some makers use the opposite sign for the inclination; check the drawing.",
        ),
        sources=(NPTEL_ANGLES,),
        related=(
            "mechanical/Y-1101",
            "mechanical/Y-1107",
            "mechanical/Y-2001",
        ),
        formula=_formula,
    )
)
