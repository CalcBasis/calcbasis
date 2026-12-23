"""mechanical/K-5003 — bar forces of a square lattice mast."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5003"


def _formula(v, ctx):
    width, panel = v["width"], v["panel_height"]
    axial, moment = v["axial_force"] / 4.0, v["moment"]
    square = moment / (2.0 * width)
    diagonal = moment / (math.sqrt(2.0) * width)
    chord, pull = axial + diagonal, diagonal - axial
    twist = v["torsion"] / (2.0 * width)
    face = v["shear"] / 2.0 + twist
    face_diagonal = v["shear"] / (2.0 * math.sqrt(2.0)) + twist
    bar = math.hypot(width, panel)
    lacing = face * bar / (v["diagonals"] * width)
    result = {
        "chord_compression": chord,
        "chord_tension": pull,
        "chord_square": axial + square,
        "lacing_force": lacing,
        "face_shear": face,
        "face_shear_diagonal": face_diagonal,
        "torsion_share": twist,
        "lacing_length": bar,
        "lacing_angle": math.degrees(math.atan2(panel, width)),
    }
    if v["chord_area"] is not None:
        result["chord_stress"] = 10.0 * chord / v["chord_area"]
    if v["lacing_area"] is not None:
        result["lacing_stress"] = 10.0 * lacing / v["lacing_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane mast: chord and diagonal forces",
        version="1.0.0",
        summary="Forces in the four chords and in the diagonals of a square lattice mast from axial force, moment, shear and torsion, with the jib over a face and over a corner.",
        keywords=(
            "tower crane mast chord force",
            "square lattice mast bar forces",
            "mast section diagonal bracing force",
            "tower crane torsion lacing",
            "塔身 主弦杆 内力",
            "塔吊 标准节 主肢 轴力",
            "塔身 腹杆 内力",
        ),
        inputs=(
            positive("width", "Distance between the centre lines of the chords.", "m", "a"),
            positive("panel_height", "Height that one diagonal covers.", "m", "p"),
            Param("axial_force", "Weight above this section and load.", unit="kN", symbol="N", hard_min=0.0),
            Param("moment", "Largest moment at this section, in any direction.", unit="kN*m", symbol="M", hard_min=0.0),
            optional_zero("shear", "Shear force at this section, in any direction.", "kN", "V", "no shear"),
            optional_zero("torsion", "Torsion from slewing and wind on the jib.", "kN*m", "T", "no torsion"),
            Param(
                "diagonals",
                "Diagonals that share the shear of one face at one height: 1 for single lacing, 2 for crossed bars.",
                unit="1",
                symbol="n",
                default=1,
                default_reason="single lacing",
                hard_min=1,
                hard_max=4,
                whole=True,
            ),
            positive("chord_area", "Area of one chord, for the stress.", "cm**2", "A_c", required=False),
            positive("lacing_area", "Area of one diagonal, for the stress.", "cm**2", "A_d", required=False),
        ),
        outputs=(
            Output("chord_compression", "Largest compression in a chord, jib over a corner.", "kN", "C"),
            Output(
                "chord_tension", "Tension in the chord on the other side. Negative: it stays in compression.", "kN", "Z"
            ),
            Output("chord_square", "Compression in a chord with the jib over a face.", "kN", "C_s"),
            Output("lacing_force", "Largest force in a diagonal, tension or compression.", "kN", "D"),
            Output("face_shear", "Shear of one face, force along the face.", "kN", "Q"),
            Output("face_shear_diagonal", "Shear of one face, force over a corner.", "kN", "Q_d"),
            Output("torsion_share", "Part of the face shear from torsion.", "kN", "Q_T"),
            Output("lacing_length", "Length of a diagonal between the chord lines.", "m", "d"),
            Output("lacing_angle", "Diagonal against the horizontal.", "deg", "α"),
            Output("chord_stress", "Mean stress in the chord.", "MPa", "σ_c"),
            Output("lacing_stress", "Mean stress in the diagonal.", "MPa", "σ_d"),
        ),
        formulas=(
            "C = N/4 + M/(√2·a), Z = M/(√2·a) − N/4",
            "C_s = N/4 + M/(2·a)",
            "Q_T = T/(2·a), Q = V/2 + Q_T, Q_d = V/(2·√2) + Q_T",
            "d = √(a² + p²), α = arctan(p/a), D = Q·d/(n·a)",
            "σ_c = C/A_c, σ_d = D/A_d",
        ),
        assumptions=(
            "Four equal chords in a square, four equal faces, and joints that act as hinges.",
            "Cross frames keep the square in shape, so torsion spreads evenly over the four faces.",
        ),
        limitations=(
            "Enter the moment with its second-order part. Tall free masts lean, and the weight then adds to the moment.",
            "In single lacing the chord forces step at each joint. The page gives the value for the moment at the joint.",
            "Bending of the chords between the joints, buckling and the joints of the mast sections are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5201", "mechanical/K-2401", "mechanical/K-1404", "mechanical/K-7002"),
        formula=_formula,
    )
)
