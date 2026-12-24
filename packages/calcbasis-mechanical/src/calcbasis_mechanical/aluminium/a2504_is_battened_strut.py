"""mechanical/A-2504 — battened and laced struts (IS 8147:1976)."""

from __future__ import annotations

from math import atan2, degrees, radians, sin

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-2504"


def _formula(v, ctx):
    shear = 0.025 * v["force"]
    plane = 0.5 * shear
    a, d = v["part_distance"], v["spacing"]
    part = d / v["component_radius"]
    out = {"transverse_shear": shear, "plane_shear": plane, "component_slenderness": part}
    own = v["slenderness_parallel"]
    if v["system"] == "battens":
        largest = min(0.7 * v["slenderness_cross"], 50.0)
        stiff = 50.0 if v["flanged"] == "yes" else 36.0
        out |= {
            "least_length": 0.75 * a,
            "least_thickness": max(a / stiff, 2.5),
            "fastening_shear": shear * d / (2.0 * a),
            "fastening_moment": shear * d / 4.0,
        }
        cross = 0.8 * own
        out |= {"largest_spacing": largest * v["component_radius"], "component_limit": largest}
        if part > largest * (1.0 + EPS):
            ctx.warn("spacing", "The battens are too far apart for the slenderness of one part.")
    else:
        angle = degrees(atan2(a, d if v["system"] == "double_lacing" else 0.5 * d))
        bars = 2.0 if v["system"] == "double_lacing" else 1.0
        out |= {"lacing_angle": angle, "bar_force": plane / (bars * sin(radians(angle)))}
        cross = own
        if not 40.0 * (1.0 - EPS) <= angle <= 70.0 * (1.0 + EPS):
            ctx.warn("lacing_angle", "Lacing bars must lie at 40 to 70 degrees to the length of the strut.")
    out["cross_limit"] = cross
    if v["slenderness_cross"] > cross * (1.0 + EPS):
        ctx.warn("axes", "The strut is too slender about the axis across the battens or lacing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Battened and laced aluminium struts (IS 8147)",
        version="1.0.0",
        summary=(
            "Transverse shear, batten size and fastening forces, lacing bar force and angle, and "
            "slenderness limits of aluminium struts made of two parts, by IS 8147."
        ),
        keywords=(
            "IS 8147 battened strut 2.5 percent shear",
            "aluminium laced column lacing bar force",
            "batten plate thickness aluminium strut",
            "铝合金 印标 缀板柱 缀条柱",
            "铝合金 IS 8147 格构式 压杆 缀板",
        ),
        inputs=(
            choice(
                "system",
                "battens, single_lacing or double_lacing (crossed bars), in two parallel planes.",
                "battens",
                "single_lacing",
                "double_lacing",
            ),
            load("force", "Total compressive force.", "kN", "P"),
            positive("part_distance", "Distance between the lines of fasteners or welds of the two parts.", "mm", "a"),
            positive(
                "spacing",
                (
                    "Spacing of battens between centres, or length along the strut from one lacing joint to the "
                    "next on the same part."
                ),
                "mm",
                "d",
            ),
            positive("component_radius", "Least radius of gyration of one part.", "mm", "r_1"),
            positive(
                "slenderness_parallel",
                "Slenderness of the strut about the axis parallel to the planes of battens or lacing.",
                "1",
                "λ_p",
            ),
            positive("slenderness_cross", "Slenderness about the axis perpendicular to these planes.", "1", "λ_x"),
            choice(
                "flanged",
                "yes for channels, or plates with flanges at least a/12 wide along their edges.",
                "no",
                "yes",
                default="no",
                default_reason="Flat plates need more thickness.",
            ),
        ),
        outputs=(
            Output("transverse_shear", "Transverse shear force for both planes together.", "kN", "S"),
            Output("plane_shear", "Shear force in one plane.", "kN", "S_1"),
            Output("least_length", "Least length of a batten along the strut.", "mm", "e_min"),
            Output("least_thickness", "Least thickness of a batten.", "mm", "t_min"),
            Output(
                "fastening_shear", "Shear force along the strut on the fasteners of one batten to one part.", "kN", "V"
            ),
            Output("fastening_moment", "Moment on the same fasteners.", "N*m", "M"),
            Output("lacing_angle", "Angle between bar and strut.", "deg", "θ"),
            Output("bar_force", "Force in one lacing bar.", "kN", "F"),
            Output("component_slenderness", "Slenderness of one part between joints.", "1", "λ_1"),
            Output("component_limit", "Largest slenderness of one part, battens.", "1", "λ_1,max"),
            Output("largest_spacing", "Largest batten spacing.", "mm", "d_max"),
            Output("cross_limit", "Largest slenderness about the perpendicular axis.", "1", "λ_x,max"),
        ),
        formulas=(
            "S = 0.025·P, S_1 = S/2",
            "battens: e_min = 0.75·a, t_min = max(a/36, 2.5 mm), with flanges max(a/50, 2.5 mm)",
            "battens: V = S·d/(2·a), M = S·d/4",
            "battens: λ_1 = d/r_1 ≤ min(0.7·λ_x, 50), λ_x ≤ 0.8·λ_p",
            "lacing: tan θ = a/(d/2) (single) or a/d (double), 40° ≤ θ ≤ 70°",
            "lacing: F = S_1/sin θ (single) or S_1/(2·sin θ) (double), λ_x ≤ λ_p",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "Two parallel planes share the shear equally.",
        ),
        limitations=(
            IS_NOTE,
            "End moments and side loads must be added to the shear.",
            "Tie plates at the ends and at gaps in the lacing follow the rules for battens.",
            "The effective length of a battened strut is 10 % longer (A-2402).",
        ),
        sources=(is8147("8.2.6 and 8.2.7", "Battened and laced struts."),),
        related=(
            "mechanical/A-2402",
            "mechanical/A-2401",
            "mechanical/A-2501",
        ),
        formula=_formula,
    )
)
