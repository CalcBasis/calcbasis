"""mechanical/J-6104 — deflection of a timber beam (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-6104"


_LIMIT = {  # Table 4.3.15, without the purlin
    "rafter": 150.0,
    "ceiling": 250.0,
    "floor": 250.0,
    "stud_rigid": 360.0,
    "stud_flexible": 250.0,
    "roof_industrial": 120.0,
    "roof_no_plaster": 180.0,
    "roof_plaster": 240.0,
}


def _formula(v, ctx):
    span, middle = 1000.0 * v["span"], v["width"]
    if v["section"] == "log":
        middle += 9.0 * v["span"] / 2.0
        inertia = math.pi * middle**4 / 64.0
    else:
        if v["depth"] is None:
            raise missing(CALC_ID, "a rectangle needs depth.", "Give the depth of the section.")
        middle = v["depth"]
        inertia = v["width"] * middle**3 / 12.0
    if v["uniform_load"] + v["point_load"] == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give uniform_load, point_load or both.")
    stiffness = v["modulus"] * inertia
    sag = 5.0 * v["uniform_load"] * span**4 / (384.0 * stiffness) + 1000.0 * v["point_load"] * span**3 / (
        48.0 * stiffness
    )
    ratio = (200.0 if v["span"] <= 3.3 else 250.0) if v["use"] == "purlin" else _LIMIT[v["use"]]
    limit = span / ratio
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    return {
        "utilization": sag / limit,
        "deflection": sag,
        "limit": limit,
        "limit_ratio": ratio,
        "diameter_middle": middle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a timber beam (GB 50005)",
        version="1.0.0",
        summary="Deflection of a simply supported timber beam or log under uniform load and a point load at mid-span against the limit for its use.",
        keywords=(
            "deflection",
            "deflection limit",
            "purlin",
            "joist",
            "挠度",
            "挠度限值",
            "檩条",
            "搁栅",
            "原木",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("span", "Span.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "section",
                "rectangle, or log with the diameter at its thin end; it grows by 9 mm per metre.",
                kind="choice",
                choices=("rectangle", "log"),
                required=False,
                default="rectangle",
                default_reason="a sawn or glued beam",
            ),
            Param(
                "width",
                "Width of the rectangle, or diameter of the log at its thin end.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the rectangle.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("uniform_load", "Uniform load, characteristic combination.", unit="kN/m", symbol="q_k", hard_min=0.0),
            Param(
                "point_load",
                "Point load at mid-span, characteristic combination.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity, with its adjustments.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "use",
                "purlin, rafter, ceiling, floor (beams and joists), stud_rigid and stud_flexible (wall studs behind a rigid or flexible lining), roof_industrial, roof_no_plaster and roof_plaster (main beams of roofs, without or with a plastered ceiling).",
                kind="choice",
                choices=(
                    "purlin",
                    "rafter",
                    "ceiling",
                    "floor",
                    "stud_rigid",
                    "stud_flexible",
                    "roof_industrial",
                    "roof_no_plaster",
                    "roof_plaster",
                ),
            ),
        ),
        outputs=(
            Output("utilization", "Deflection over its limit.", "1", "U"),
            Output("deflection", "Deflection at mid-span.", "mm", "w"),
            Output("limit", "Limit.", "mm", "w_lim"),
            Output("limit_ratio", "Span over the limit.", "1", "n"),
            Output("diameter_middle", "Depth, or diameter of the log at mid-span.", "mm", "d_m"),
        ),
        formulas=(
            "w = 5·q_k·l⁴/(384·E·I) + P·l³/(48·E·I) ≤ w_lim",
            "log: I = π·d_m⁴/64, d_m = b + 9 mm/m·l/2",
            "w_lim = l/n; n = 200, 250 (purlin up to 3.3 m, above), 150 (rafter), 250 (ceiling, floor), 360, 250 (stud), 120, 180, 240 (roof beam)",
        ),
        assumptions=(
            "The beam lies on two supports and bends about one axis.",
            "Shear deflection is left out.",
        ),
        limitations=(
            GB_SCOPE,
            "For an uncut log the modulus may be raised by 15 %, for wet timber it falls by 10 %; see mechanical/J-5002.",
            "The standard has no separate check for creep; under a high permanent load the sag grows with time.",
        ),
        sources=(gb50005("5.2.9, 4.3.15, 4.3.18, Table 4.3.15", "Equation 5.2.9, the limits and the taper of logs."),),
        related=(
            "mechanical/J-6101",
            "mechanical/J-6105",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
