"""mechanical/K-3410 — deflection of a gantry girder with its legs."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3410"


def _formula(v, ctx):
    span, arm, load = v["span"], v["overhang"], v["load"]
    stiff = v["elastic_modulus"] * v["girder_inertia"] * 0.01  # kN·m²
    beam = stiff / span
    if v["legs"] == "stiff":
        leg = v["elastic_modulus"] * v["leg_inertia"] * 0.01 / v["height"]
    else:
        leg = 0.0
    corner = load * span / 8.0 * 3.0 * leg / (3.0 * leg + 2.0 * beam)
    middle = load * span**3 / (48.0 * stiff) - corner * span**2 / (8.0 * stiff)
    result = {
        "corner_moment": corner,
        "side_force": corner / v["height"],
        "middle_deflection": middle * 1000.0,
        "middle_ratio": span / middle,
    }
    if arm > 0.0:
        near, far = 1.5 * leg + 4.0 * beam, 2.0 * beam - 1.5 * leg
        turn = load * arm * near / (near**2 - far**2)
        tip = turn * arm + load * arm**3 / (3.0 * stiff)
        result["corner_rotation"] = turn * 1000.0
        result["end_deflection"] = tip * 1000.0
        result["end_ratio"] = arm / tip
    if v["least_ratio"] is not None and result["middle_ratio"] < v["least_ratio"]:
        ctx.warn("too_soft", "The girder sinks more in the middle than the limit allows.")
    if v["least_end_ratio"] is not None and arm > 0.0 and result["end_ratio"] < v["least_end_ratio"]:
        ctx.warn("overhang_too_soft", "The overhang sinks more at its end than the limit allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Gantry crane girder deflection with its legs",
        version="1.0.0",
        summary="Deflection of a gantry crane girder in the middle and at the end of an overhang, with legs that are stiffly joined or hinged, and the ratios of span and overhang to it.",
        keywords=(
            "gantry crane deflection overhang",
            "portal crane girder stiffness legs",
            "cantilever end deflection gantry",
            "门式起重机 静刚度 挠度",
            "悬臂端 挠度 门架",
            "龙门吊 跨中 下挠",
        ),
        inputs=(
            Param(
                "legs",
                "Legs stiffly joined to the girder, with hinged feet that cannot slide (stiff), or legs that do not hold the girder against turning (hinged).",
                kind="choice",
                choices=("stiff", "hinged"),
            ),
            positive("load", "Load with trolley, as one force.", "kN", "P"),
            positive("span", "Distance between the legs.", "m", "l"),
            optional_zero("overhang", "Length of the overhang.", "m", "c", "no overhang"),
            positive("height", "Height of the legs up to the girder axis.", "m", "h"),
            positive("girder_inertia", "Second moment of area of the girder.", "cm**4", "I_b"),
            positive("leg_inertia", "Second moment of area of a leg in the plane of the frame.", "cm**4", "I_c"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive("least_ratio", "Least ratio of span to deflection, from your code.", None, "r_1", required=False),
            positive("least_end_ratio", "Least ratio of overhang to deflection.", None, "r_2", required=False),
        ),
        outputs=(
            Output("corner_moment", "Moment at the corners with the load in the middle.", "kN*m", "M_e"),
            Output("side_force", "Side force at each foot then.", "kN", "H"),
            Output("middle_deflection", "Deflection in the middle, load in the middle.", "mm", "f_1"),
            Output("middle_ratio", "Span over this deflection.", "1", "n_1"),
            Output("corner_rotation", "Rotation of the near corner, load at the end of the overhang.", "mrad", "θ"),
            Output("end_deflection", "Deflection of the end, load there.", "mm", "f_2"),
            Output("end_ratio", "Overhang over this deflection.", "1", "n_2"),
        ),
        formulas=(
            "k_b = E·I_b/l, k_c = E·I_c/h, hinged legs: k_c = 0",
            "M_e = P·l/8·3·k_c/(3·k_c + 2·k_b), H = M_e/h",
            "f_1 = P·l³/(48·E·I_b) − M_e·l²/(8·E·I_b), n_1 = l/f_1",
            "θ = P·c·a/(a² − b²), a = 3·k_c/2 + 4·k_b, b = 2·k_b − 3·k_c/2",
            "f_2 = θ·c + P·c³/(3·E·I_b), n_2 = c/f_2",
        ),
        assumptions=(
            "The girder has the same section over its whole length, and both legs are the same.",
            "Shortening of the legs and shear in the girder are left out.",
            "With stiff legs, the top of the frame can move sideways.",
        ),
        limitations=(
            "Wheels that slide on the rail take away the side force. The middle then sinks as with hinged legs.",
            "Own weight is left out, since camber usually takes it up.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-2501", "mechanical/K-3402", "mechanical/K-3405", "mechanical/K-1413"),
        formula=_formula,
    )
)
