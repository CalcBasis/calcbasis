"""mechanical/K-4015 — reach, height and clearance of a boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4015"


def _formula(v, ctx):
    boom, jib, offset = v["boom_length"], v["jib_length"], math.radians(v["jib_offset"])
    ahead, foot = v["foot_offset"], v["foot_height"]
    if (v["boom_angle"] is None) == (v["radius"] is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: enter either boom_angle or radius.",
            hint="Leave one of the two empty; the page finds it from the other.",
        )
    reach = math.sqrt(boom**2 + jib**2 + 2.0 * boom * jib * math.cos(offset))
    bend = math.atan2(jib * math.sin(offset), boom + jib * math.cos(offset))
    if v["boom_angle"] is not None:
        angle = math.radians(v["boom_angle"])
    else:
        ratio = (v["radius"] - ahead) / reach
        if not -1.0 <= ratio <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the boom cannot reach a radius of {v['radius']:g} m.",
                hint=f"The longest radius of this boom is {reach + ahead:.4g} m.",
            )
        angle = bend + math.acos(ratio)
        if angle > math.pi / 2.0 + 1e-12:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the boom would lean backward at this radius.",
                hint="Enter a longer radius, or a shorter boom.",
            )
    radius = ahead + boom * math.cos(angle) + jib * math.cos(angle - offset)
    head = foot + boom * math.sin(angle) + jib * math.sin(angle - offset)
    hook = head - v["block_length"]
    out = {
        "working_radius": radius,
        "angle": math.degrees(angle),
        "head_height": head,
        "hook_height": hook,
        "lift_height": hook - v["load_height"],
        "boom_tip_height": foot + boom * math.sin(angle),
    }
    if v["edge_distance"] is not None and v["edge_height"] is not None:
        x, z = v["edge_distance"] - ahead, v["edge_height"] - foot
        along = x * math.cos(angle) + z * math.sin(angle)
        across = x * math.sin(angle) - z * math.cos(angle)
        if along > boom:
            across = math.copysign(math.hypot(along - boom, across), across)
        elif along < 0.0:
            across = math.copysign(math.hypot(along, across), across)
        out["edge_clearance"] = across - v["boom_depth"] / 2.0
        if out["edge_clearance"] < 0.0:
            ctx.warn("boom_hits_edge", "The boom touches the edge of the building. Use a longer boom or a jib.")
    if out["lift_height"] < 0.0:
        ctx.warn("too_low", "The hook is lower than the load needs. Raise the boom or use a longer one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane boom: radius, hook height and clearance",
        version="1.0.0",
        summary="Radius, hook height and boom angle of a crane from the lengths of boom and jib, and the clearance between the boom and the edge of a building.",
        keywords=(
            "crane boom angle radius height",
            "boom length lifting height",
            "boom clearance building edge",
            "jib offset hook height",
            "臂架仰角 幅度",
            "起升高度 臂长",
            "吊臂 建筑物 净距",
        ),
        inputs=(
            positive("boom_length", "From the pivot at the foot to the boom head.", "m", "L"),
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal. Leave empty to find it from the radius.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "radius",
                "Wanted radius, from the slew axis to the hook. Leave empty when the angle is known.",
                unit="m",
                symbol="R",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "foot_offset",
                "Pivot of the boom in front of the slew axis. Negative when it lies behind.",
                unit="m",
                symbol="a",
                default=0.0,
                default_reason="on the slew axis",
            ),
            optional_zero("foot_height", "Height of the pivot above the ground.", "m", "h_0", "at ground level"),
            optional_zero("jib_length", "Length of the jib on the boom head.", "m", "l", "no jib"),
            Param(
                "jib_offset",
                "Angle of the jib below the line of the boom.",
                unit="deg",
                symbol="δ",
                default=0.0,
                default_reason="in line with the boom",
                hard_min=0.0,
                hard_max=90.0,
            ),
            optional_zero(
                "block_length", "From the head down to the hook at its highest place.", "m", "c", "not counted"
            ),
            optional_zero(
                "load_height",
                "Height of the hook that the lift needs: place of the load, its height, slings and a margin.",
                "m",
                "H_L",
                "not checked",
            ),
            optional_zero("boom_depth", "Depth of the boom section.", "m", "d", "line without depth"),
            Param(
                "edge_distance",
                "Horizontal distance from the slew axis to the edge of the building.",
                unit="m",
                symbol="x_e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "edge_height",
                "Height of this edge above the ground.",
                unit="m",
                symbol="z_e",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("working_radius", "Radius from the slew axis to the hook.", "m", "R_h"),
            Output("angle", "Angle of the boom.", "deg", "θ_b"),
            Output("head_height", "Height of the head that carries the hook.", "m", "H_t"),
            Output("hook_height", "Largest height of the hook.", "m", "H_h"),
            Output("lift_height", "Hook height above the height that the lift needs.", "m", "ΔH"),
            Output("boom_tip_height", "Height of the boom head below the jib.", "m", "H_b"),
            Output("edge_clearance", "Clear distance between the lower side of the boom and the edge.", "m", "s_e"),
        ),
        formulas=(
            "A = √(L² + l² + 2·L·l·cos δ), ψ = arctan(l·sin δ/(L + l·cos δ)), θ_b = ψ + arccos((R − a)/A)",
            "R_h = a + L·cos θ_b + l·cos(θ_b − δ)",
            "H_b = h_0 + L·sin θ_b, H_t = H_b + l·sin(θ_b − δ)",
            "H_h = H_t − c, ΔH = H_h − H_L",
            "s_e = (x_e − a)·sin θ_b − (z_e − h_0)·cos θ_b − d/2 for an edge beside the boom",
        ),
        assumptions=(
            "Boom and jib are straight and do not bend under the load.",
            "The hook hangs below the centre of the head sheave.",
        ),
        limitations=(
            "A loaded boom bends and the radius grows. Read the rated load for the radius with the load.",
            "Only the boom is checked against the edge. Check the jib, the load and its slings on a drawing.",
            "The size of the head sheave is left out.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-4109", "mechanical/K-7003"),
        formula=_formula,
    )
)
