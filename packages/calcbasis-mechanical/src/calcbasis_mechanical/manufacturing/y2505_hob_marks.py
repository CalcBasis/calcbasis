"""mechanical/Y-2505 — feed marks and profile facets in hobbing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FEED_MARKS, one_of, scope_error

CALC_ID = "mechanical/Y-2505"


def _formula(v, ctx):
    radius, slope = v["hob_diameter"] / 2.0, math.sin(math.radians(v["pressure_angle"]))
    lean = math.cos(math.radians(v["helix_angle"]))
    if one_of(CALC_ID, v, ("feed", "allowed_depth")) == "feed":
        spacing = v["feed"] / lean
    else:
        root = v["allowed_depth"] / 1000.0 / slope
        if root > radius:
            raise scope_error(CALC_ID, "the depth allowed is larger than the hob.", "Give it in micrometres.")
        spacing = 2.0 * math.sqrt(root * (2.0 * radius - root))
    if spacing > 2.0 * radius:
        raise scope_error(CALC_ID, "the feed is larger than the hob.", "Give the feed per turn of the gear.")
    half = spacing / 2.0
    root = half**2 / (radius + math.sqrt(max(0.0, radius**2 - half**2)))
    facets = math.pi**2 * v["hob_starts"] ** 2 * v["module"] * slope / (4.0 * v["gear_teeth"] * v["gashes"] ** 2)
    return {
        "feed_result": spacing * lean,
        "flank_marks": 1000.0 * root * slope,
        "root_marks": 1000.0 * root,
        "profile_facets": 1000.0 * facets,
        "mark_spacing": spacing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Feed marks and profile facets in hobbing",
        version="1.0.0",
        summary="Depth of the feed marks along the tooth and of the facets across the profile that a hob leaves, and the axial feed for an allowed depth of the marks.",
        keywords=(
            "hobbing",
            "feed marks",
            "scallop",
            "generating cuts",
            "tooth flank",
            "滚齿",
            "走刀波纹",
            "包络误差",
            "轴向进给",
        ),
        inputs=(
            Param(
                "hob_diameter",
                "Outside diameter of the hob.",
                unit="mm",
                symbol="d_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed",
                "Axial feed per turn of the gear.",
                unit="mm",
                symbol="f_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_depth",
                "Depth of the marks allowed, normal to the flank, to get the feed.",
                unit="um",
                symbol="δ_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("module", "Normal module.", unit="mm", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param("gear_teeth", "Teeth of the gear.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "helix_angle",
                "Helix angle of the gear.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="spur gear",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="α",
                required=False,
                default=20.0,
                default_reason="usual profile",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "hob_starts",
                "Starts of the hob.",
                symbol="z_0",
                required=False,
                default=1.0,
                default_reason="single start",
                hard_min=1.0,
                whole=True,
            ),
            Param("gashes", "Gashes around the hob.", symbol="i", hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("feed_result", "Axial feed.", "mm", "f_r"),
            Output("flank_marks", "Depth of the feed marks normal to the flank.", "um", "δ_x"),
            Output("root_marks", "Depth of the feed marks in the root.", "um", "δ_r"),
            Output("profile_facets", "Depth of the facets of the profile.", "um", "δ_y"),
            Output("mark_spacing", "Distance of the marks along the tooth.", "mm", "s_x"),
        ),
        formulas=(
            "s_x = f_a/cos β",
            "δ_r = R − √(R² − s_x²/4), R = d_a/2",
            "δ_x = δ_r·sin α",
            "δ_y = π²·z_0²·m·sin α/(4·z·i²)",
        ),
        assumptions=("The hob runs true and its axis stands across the tooth.",),
        limitations=(
            "Runout of the hob adds longer waves.",
            "The facets are taken at the pitch circle; near the tip they are deeper.",
        ),
        sources=(FEED_MARKS,),
        related=(
            "mechanical/Y-2501",
            "mechanical/Y-2107",
            "mechanical/Y-2506",
        ),
        formula=_formula,
    )
)
