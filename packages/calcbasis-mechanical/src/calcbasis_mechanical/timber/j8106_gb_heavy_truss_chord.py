"""mechanical/J-8106 — moments and buckling lengths in trusses of sawn timber or logs (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-8106"


def _formula(v, ctx):
    along = side = v["panel_length"]
    if v["member"] != "web":
        if v["lateral_distance"] is None:
            raise missing(
                CALC_ID, "a chord needs lateral_distance.", "Give the distance of the purlins that are tied to it."
            )
        side = v["lateral_distance"]
    if v["section"] == "log":
        radii = (v["depth"] / 4.0,) * 2
    elif v["width"] is None:
        raise missing(CALC_ID, "a rectangle needs its width.", "Give width.")
    else:
        radii = v["depth"] / math.sqrt(12.0), v["width"] / math.sqrt(12.0)
    slender = max(1000.0 * along / radii[0], 1000.0 * side / radii[1])
    limit = 120.0 if v["importance"] == "main" else 150.0
    if slender > limit * (1.0 + 1e-9):
        ctx.warn("too_slender", "The member is more slender than Table 4.3.17 allows.")
    load = v["dead_load"] + v["live_load"]
    out = {
        "in_plane_length": along,
        "out_of_plane_length": side,
        "slenderness": slender,
        "utilization": slender / limit,
    }
    if v["member"] == "top_chord":
        out["midspan_moment"] = load * along**2 / 8.0
        out["joint_moment"] = -load * along**2 / 10.0
        out["joint_load"] = load * along
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moments and buckling lengths in trusses of sawn timber or logs (GB 50005)",
        version="1.0.0",
        summary="Moments of a top chord that is loaded between the joints of a sawn timber or log truss, the load on a joint, and the effective lengths and slenderness of its compressed members.",
        keywords=(
            "timber truss",
            "top chord moment",
            "effective length",
            "purlin",
            "log truss",
            "方木原木桁架",
            "上弦",
            "节间荷载",
            "计算长度",
            "檩条",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "member",
                "Compressed member. bottom_chord: in frames and arched trusses.",
                kind="choice",
                choices=("top_chord", "web", "bottom_chord"),
            ),
            Param(
                "panel_length",
                "Distance between the joints of the member.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_distance",
                "Distance between the purlins or braces that hold a chord sideways. Not needed for a web member.",
                unit="m",
                symbol="l_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section",
                "rectangle or log.",
                kind="choice",
                choices=("rectangle", "log"),
                required=False,
                default="rectangle",
                default_reason="sawn timber",
            ),
            Param(
                "depth",
                "Depth of the section in the plane of the truss, or the mean diameter of a log.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the section, for a rectangle.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_load",
                "Even design dead load across the top chord, per metre of the chord.",
                unit="kN/m",
                symbol="g",
                required=False,
                default=0.0,
                default_reason="loads only at the joints",
                hard_min=0.0,
            ),
            Param(
                "live_load",
                "Even design live or snow load across the top chord.",
                unit="kN/m",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="loads only at the joints",
                hard_min=0.0,
            ),
            Param(
                "importance",
                "main: chords and the members at the supports, limit 120. other: limit 150.",
                kind="choice",
                choices=("main", "other"),
                required=False,
                default="main",
                default_reason="chords and end members",
            ),
        ),
        outputs=(
            Output("midspan_moment", "Moment between two joints.", "kN*m", "M_l"),
            Output("joint_moment", "Moment at a joint, negative: tension at the top.", "kN*m", "M_j"),
            Output("joint_load", "Load that goes to an inner joint.", "kN", "P_j"),
            Output("in_plane_length", "Effective length in the plane of the truss.", "m", "l_0x"),
            Output("out_of_plane_length", "Effective length sideways.", "m", "l_0y"),
            Output("slenderness", "Larger slenderness ratio.", "1", "λ"),
            Output("utilization", "Slenderness over its limit.", "1", "u"),
        ),
        formulas=(
            "M_l = (g + q)·l²/8, M_j = -(g + q)·l²/10",
            "P_j = (g + q)·l",
            "l_0x = l; l_0y = l_y for chords, l for web members",
            "λ = max(l_0x/i_x, l_0y/i_y) ≤ 120 or 150",
        ),
        assumptions=(
            "The joints are hinges for the axial forces, with all loads moved to the joints.",
            "Panels next to each other have the same length.",
        ),
        limitations=(
            GB_SCOPE,
            "For trusses of sawn timber and logs. Light trusses with nail plates have their own rules (mechanical/J-8101).",
            "Check the chord with the axial force and these moments, at the joint and between joints (mechanical/J-6202).",
            "Only purlins that are tied to the chord count. Those at the joints and those that belong to a bracing must be tied in any case.",
        ),
        sources=(
            gb50005(
                "7.5.5, 7.5.6 and 4.3.17",
                "Equation 7.5.5, effective lengths of compressed members and limits of the slenderness.",
            ),
        ),
        related=(
            "mechanical/J-6202",
            "mechanical/J-6002",
            "mechanical/J-8101",
            "mechanical/J-8113",
        ),
        formula=_formula,
    )
)
