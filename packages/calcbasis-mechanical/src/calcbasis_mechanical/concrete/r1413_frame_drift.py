"""mechanical/R-1413 — Drift of a tall frame."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-1413"


def _formula(v, ctx):
    height, storey = v["height"], v["storey_height"]
    if storey > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: storey_height is above height.", hint="height goes from the base to the roof."
        )
    line, top = v["line_load"], v["top_force"]
    if line <= 0.0 and top <= 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: there is no load.", hint="Give line_load, top_force or both.")
    even = v["load_shape"] == "even"
    rigid = v["storey_stiffness"] * storey
    bending = v["concrete_modulus"] * v["edge_column_area"] * v["frame_width"] ** 2 / 2.0 / 1e3
    base = line * height * (1.0 if even else 0.5) + top
    moment = line * height**2 * (0.5 if even else 1.0 / 3.0) + top * height
    shear = line * height**2 / (2.0 if even else 3.0) / rigid + top * height / rigid
    axial = line * height**4 * (1.0 / 8.0 if even else 11.0 / 120.0) / bending + top * height**3 / 3.0 / bending
    whole = shear + axial
    return {
        "top_drift": 1e3 * whole,
        "shear_drift": 1e3 * shear,
        "axial_drift": 1e3 * axial,
        "axial_share": 100.0 * axial / whole,
        "slenderness": height / whole,
        "base_shear": base,
        "base_moment": moment,
        "column_force": moment / v["frame_width"],
        "first_storey_drift": 1e3 * base / v["storey_stiffness"],
        "first_storey_ratio": storey * v["storey_stiffness"] / base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drift of a tall frame",
        version="1.0.0",
        summary="Sideways movement at the top of a regular frame under wind or a similar load, from the bending of beams and columns and from the length change of the edge columns.",
        keywords=(
            "frame drift",
            "sway",
            "shear deformation",
            "column shortening",
            "bending deformation",
            "wind drift",
            "lateral stiffness",
            "框架侧移",
            "剪切变形",
            "柱轴向变形",
            "弯曲变形",
            "顶点位移",
        ),
        inputs=(
            positive("height", "Height of the frame.", "m", "H"),
            positive("storey_height", "Height of one storey.", "m", "h"),
            Param(
                "load_shape",
                "Line load over the height. even: the same everywhere. triangle: zero at the base and largest at the top.",
                kind="choice",
                choices=("even", "triangle"),
                default="even",
                default_reason="wind on a low building",
            ),
            zero(
                "line_load",
                "Line load on the frame. For a triangle, its value at the top.",
                "kN/m",
                "q",
                "no line load",
            ),
            zero("top_force", "Single force at the top.", "kN", "P", "no single force"),
            positive(
                "storey_stiffness",
                "Force that moves one storey by one metre, from all columns of the storey together.",
                "kN/m",
                "D",
            ),
            positive("frame_width", "Distance between the axes of the two edge columns.", "m", "B"),
            positive("edge_column_area", "Area of one edge column.", "mm**2", "A_c"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
        ),
        outputs=(
            Output("top_drift", "Drift at the top.", "mm", "u"),
            Output("shear_drift", "Part from the bending of beams and columns.", "mm", "u_M"),
            Output("axial_drift", "Part from the length change of the edge columns.", "mm", "u_N"),
            Output("axial_share", "Share of this second part.", "percent", "p_N"),
            Output("slenderness", "Height over drift.", "1", "H_u"),
            Output("base_shear", "Force at the base.", "kN", "V_0"),
            Output("base_moment", "Moment at the base.", "kN*m", "M_0"),
            Output("column_force", "Force of each edge column at the base from this moment.", "kN", "N_c"),
            Output(
                "first_storey_drift", "Drift of the lowest storey, if the force there is the base shear.", "mm", "δ_1"
            ),
            Output("first_storey_ratio", "Storey height over this drift.", "1", "h_δ"),
        ),
        formulas=(
            "V_0 = q·H + P, or q·H/2 + P for a triangle",
            "M_0 = q·H²/2 + P·H, or q·H²/3 + P·H",
            "u_M = (q·H²/2 + P·H)/(D·h), or q·H²/3 for a triangle",
            "EI = E_c·A_c·B²/2",
            "u_N = (q·H⁴/8 + P·H³/3)/EI, or 11·q·H⁴/120 for a triangle",
            "u = u_M + u_N, N_c = M_0/B, δ_1 = V_0/D",
        ),
        assumptions=(
            "All storeys have the same height and stiffness, and the edge columns have the same area over the height.",
            "The whole moment goes into the two edge columns. Inner columns help a little, which is left out.",
            "The storeys are smeared over the height, so the frame works like one bar that can shear and bend.",
        ),
        limitations=(
            "For less than about five storeys the smeared frame is rough. Add up the storeys one by one there.",
            "Second order effects are not included.",
            "For columns that get thinner towards the top use a mean area, or the drift comes out too small.",
            "The storey stiffness must already include the turning of the joints.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-9501",
            "mechanical/R-1411",
            "mechanical/R-9502",
            "mechanical/R-5304",
        ),
        formula=_formula,
    )
)
