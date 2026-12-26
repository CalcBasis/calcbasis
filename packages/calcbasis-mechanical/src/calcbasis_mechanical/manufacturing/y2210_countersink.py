"""mechanical/Y-2210 — countersink, chamfer and spot drill: depth and diameter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, one_of, scope_error

CALC_ID = "mechanical/Y-2210"


def _formula(v, ctx):
    half = math.radians(v["included_angle"] / 2.0)
    slope, start, flat = math.tan(half), v["hole_diameter"], v["tip_flat"]
    given = one_of(CALC_ID, v, ("surface_diameter", "chamfer_depth", "tool_depth"))
    # without a hole the cone starts at the tip of the tool
    inner = max(start, flat)
    if given == "surface_diameter":
        surface = v["surface_diameter"]
    elif given == "chamfer_depth":
        surface = inner + 2.0 * slope * v["chamfer_depth"]
    else:
        surface = flat + 2.0 * slope * v["tool_depth"]
    if surface <= inner:
        raise scope_error(CALC_ID, "the tool does not touch the edge of the hole.", "Go deeper or check the diameters.")
    if start < flat:
        ctx.warn("flat_cuts", "The flat tip is wider than the hole, so the tip itself has to cut.")
    width = (surface - inner) / 2.0
    return {
        "surface_diameter": surface,
        "chamfer_depth": width / slope,
        "tool_depth": (surface - flat) / (2.0 * slope),
        "chamfer_width": width,
        "face_length": width / math.sin(half),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Countersink, chamfer and spot drill: depth and diameter",
        version="1.0.0",
        summary="Plunge depth of a countersink or spot drill for a wanted diameter at the surface, or the diameter for a depth, with the travel from the first touch at the edge of the hole.",
        keywords=(
            "countersink depth",
            "chamfer",
            "spot drill",
            "countersink diameter",
            "锪孔深度",
            "沉头孔",
            "倒角深度",
            "中心钻深度",
        ),
        inputs=(
            Param(
                "hole_diameter",
                "Diameter of the hole; 0 for a spot drill in solid material.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
            ),
            Param(
                "included_angle",
                "Included angle of the tool, such as 60°, 82°, 90° or 120°.",
                unit="deg",
                symbol="θ",
                hard_max=175.0,
                hard_min=10.0,
            ),
            Param(
                "tip_flat",
                "Diameter of the flat tip of the tool.",
                unit="mm",
                symbol="d_t",
                required=False,
                default=0.0,
                default_reason="sharp point",
                hard_min=0.0,
            ),
            Param(
                "surface_diameter",
                "Diameter wanted at the surface. Give this, chamfer_depth or tool_depth.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chamfer_depth",
                "Depth of the cone below the surface. Give this, surface_diameter or tool_depth.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tool_depth",
                "Depth of the tip of the tool below the surface. Give this, surface_diameter or chamfer_depth.",
                unit="mm",
                symbol="z_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("surface_diameter", "Diameter at the surface.", "mm", "D"),
            Output(
                "chamfer_depth",
                "Depth of the cone; also the travel from the first touch at the edge of the hole.",
                "mm",
                "h",
            ),
            Output("tool_depth", "Depth of the tip of the tool below the surface.", "mm", "z_t"),
            Output("chamfer_width", "Width of the chamfer seen from above.", "mm", "b"),
            Output("face_length", "Length of the chamfer along its face.", "mm", "a"),
        ),
        formulas=(
            "h = (D − d)/(2·tan(θ/2))",
            "z_t = (D − d_t)/(2·tan(θ/2))",
            "b = (D − d)/2, a = b/sin(θ/2)",
        ),
        assumptions=("Tool and hole share one axis and the surface is flat and square to it.",),
        limitations=(
            "On a curved or tilted surface the chamfer is not even.",
            "The seat of a countersunk screw has its own dimensions in the screw standard.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/Y-2205",
            "mechanical/Y-2301",
        ),
        formula=_formula,
    )
)
