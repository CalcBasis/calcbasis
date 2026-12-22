"""mechanical/F-4007 — flow area of metering notches."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-4007"

NOTCH = Source(
    title="CalcBasis derivation: smallest section between the edge of the housing and the notch",
    license_status="own_derivation",
    note="Plane geometry. In a sloped notch the smallest section stands square on the bottom of the notch; in a flat "
    "milled notch the oil passes two sections one after the other, across the surface and along the notch.",
)

NEEDS = {
    "v_notch": ("ramp_angle", "groove_angle"),
    "u_notch": ("width", "depth"),
    "disc_notch": ("width", "depth", "cutter_radius"),
}


def _formula(v, ctx):
    shape, x, count = v["notch_shape"], v["opening"], v["count"]
    missing = [n for n in NEEDS[shape] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {shape} needs {' and '.join(missing)}.",
            hint="v_notch: ramp_angle and groove_angle; u_notch: width and depth; disc_notch: also cutter_radius.",
        )
    if shape == "v_notch":
        ramp, half = math.radians(v["ramp_angle"]), math.radians(v["groove_angle"]) / 2.0
        depth = x * math.tan(ramp)
        width = 2.0 * depth * math.tan(half)
        along = width * depth / 2.0
        area = along * math.cos(ramp)
    elif shape == "u_notch":
        r, depth = v["width"] / 2.0, v["depth"]
        if x < r:
            width = 2.0 * math.sqrt(x * (2.0 * r - x))
            surface = r**2 * math.acos(1.0 - x / r) - (r - x) * math.sqrt(x * (2.0 * r - x))
        else:
            width = 2.0 * r
            surface = math.pi * r**2 / 2.0 + width * (x - r)
        along = width * depth
        area = surface * along / math.hypot(surface, along) if x > 0.0 else 0.0
    else:
        radius, deepest, width = v["cutter_radius"], v["depth"], v["width"]
        if deepest >= radius:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the notch is as deep as the radius of the cutter. No result is returned.",
                hint="depth is the largest depth of the notch, at its open end.",
            )
        level = radius - deepest  # from the surface up to the axis of the cutter
        length = math.sqrt(radius**2 - level**2)
        if x > length:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the notch is only {length:.4g} mm long. No result is returned.",
                hint="Beyond the notch the whole edge of the spool opens: add its area with mechanical/F-4006.",
            )
        rest = length - x
        depth = math.sqrt(radius**2 - rest**2) - level
        along = width * depth
        area = width * (radius - math.hypot(level, rest))
    return {
        "flow_area": count * area,
        "area_of_one_notch": area,
        "section_along_spool": count * along,
        "width_at_edge": width,
        "depth_at_edge": depth,
        "equivalent_diameter": math.sqrt(4.0 * count * area / math.pi),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Metering notches of a spool: opening area of V, U and disc notches",
        version="1.0.0",
        summary=(
            "Flow area of the metering notches in the edge of a valve spool over its opening: sloped V notches, "
            "flat U notches made with an end mill and notches made with a disc cutter."
        ),
        keywords=(
            "metering notch area",
            "spool notch opening area",
            "V notch spool valve",
            "U notch spool",
            "triangular throttle groove",
            "节流槽",
            "三角槽过流面积",
            "U形槽过流面积",
            "阀芯节流槽面积",
            "半圆槽 盘铣槽",
        ),
        inputs=(
            Param(
                "notch_shape",
                "v_notch: triangular notch whose bottom slopes evenly. u_notch: flat bottom with a round end, made with an "
                "end mill. disc_notch: cut with a disc cutter, with a round bottom along the spool.",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            Param(
                "opening",
                "Length of the notch that lies beyond the edge of the housing.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            Param("count", "Number of notches around the spool.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "ramp_angle",
                "V notch: angle between the bottom and the axis of the spool.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=1.0,
                hard_max=80.0,
            ),
            Param(
                "groove_angle",
                "V notch: angle between the two flanks, seen along the spool.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=5.0,
                hard_max=170.0,
            ),
            positive("width", "U or disc notch: width of the cutter.", "mm", "b", required=False),
            positive(
                "depth",
                "U notch: its depth. Disc notch: its largest depth, at the open end.",
                "mm",
                "h",
                required=False,
            ),
            positive("cutter_radius", "Disc notch: radius of the cutter.", "mm", "R", required=False),
        ),
        outputs=(
            Output("flow_area", "Flow area of all notches together.", "mm**2", "A"),
            Output("area_of_one_notch", "Flow area of one notch.", "mm**2", "A_1"),
            Output("section_along_spool", "Section of all notches square to the axis, at the edge.", "mm**2", "A_q"),
            Output("width_at_edge", "Width of the notch at the edge.", "mm", "b_x"),
            Output("depth_at_edge", "Depth of the notch at the edge.", "mm", "h_x"),
            Output("equivalent_diameter", "Diameter of a round hole with the same area.", "mm", "d_e"),
        ),
        formulas=(
            "V: h_x = x·tan β, b_x = 2·h_x·tan(θ/2), A_1 = b_x·h_x·cos β/2",
            "U: r = b/2, b_x = 2·√[x·(b − x)] up to x = r, then b",
            "U: A_s = r²·arccos(1 − x/r) − (r − x)·√[x·(b − x)] up to x = r",
            "U: A_s = π·r²/2 + b·(x − r) beyond",
            "U: A_1 = A_s·b_x·h/√[A_s² + (b_x·h)²]",
            "disc: k = R − h, l = √(R² − k²), h_x = √[R² − (l − x)²] − k",
            "disc: A_1 = b·{R − √[k² + (l − x)²]}",
            "A = n·A_1, A_q = n·b_x·h_x, V: A_q = n·b_x·h_x/2, d_e = √(4·A/π)",
        ),
        assumptions=(
            (
                "The surface of the spool is taken as flat over the width of one notch, and the clearance of the "
                "spool as zero."
            ),
            ("Both sections of a U notch have the same discharge coefficient."),
        ),
        limitations=(
            ("The discharge coefficient of small openings differs from that of a sharp edge."),
            ("The area ends where the notch ends; beyond it the edge of the spool opens too."),
        ),
        sources=(NOTCH,),
        related=(
            "mechanical/F-4006",
            "mechanical/F-1401",
            "mechanical/F-4303",
            "mechanical/F-1412",
        ),
        formula=_formula,
    )
)
