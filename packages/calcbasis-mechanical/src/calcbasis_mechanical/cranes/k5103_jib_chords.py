"""mechanical/K-5103 — chords and bracing of a triangular jib."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5103"


def _formula(v, ctx):
    height, width = v["truss_height"], v["chord_spacing"]
    top_area, low_area = v["top_area"], v["bottom_area"]
    whole = top_area + 2.0 * low_area
    axial = v["compression"]
    top = v["vertical_moment"] / height - axial * top_area / whole
    middle = -v["vertical_moment"] / (2.0 * height) - axial * low_area / whole
    side = v["horizontal_moment"] / width
    slant = math.hypot(height, width / 2.0)
    face = v["vertical_shear"] * slant / (2.0 * height) + v["torsion"] * slant / (width * height)
    bottom = v["horizontal_shear"] + v["torsion"] / height
    pressed = min(middle - side, middle + side)
    pulled = max(middle - side, middle + side)
    return {
        "top_chord": top,
        "bottom_chord_low": pressed,
        "bottom_chord_high": pulled,
        "top_stress": 10.0 * top / top_area,
        "bottom_stress": 10.0 * max(abs(pressed), abs(pulled)) / low_area,
        "side_face_shear": face,
        "side_diagonal": face * math.hypot(slant, v["side_advance"]) / slant,
        "bottom_face_shear": bottom,
        "bottom_diagonal": bottom * math.hypot(width, v["bottom_advance"]) / width,
    }


def _moment(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="kN*m", symbol=symbol, default=0.0, default_reason="none")


register(
    Calculation(
        id=CALC_ID,
        name="Triangular crane jib: chord and diagonal forces",
        version="1.0.0",
        summary="Forces in the three chords and in the diagonals of a triangular lattice jib from compression, bending in both planes, shear and torsion.",
        keywords=(
            "triangular jib chord force",
            "three chord truss crane jib",
            "lattice jib torsion diagonal",
            "tower crane jib lower chord",
            "起重臂 弦杆 内力",
            "三角形截面 桁架臂",
            "起重臂 腹杆 扭矩",
        ),
        inputs=(
            positive("truss_height", "From the axis of the top chord to the plane of the bottom chords.", "m", "h"),
            positive("chord_spacing", "Distance of the two bottom chords.", "m", "b"),
            positive("top_area", "Area of the top chord.", "cm**2", "A_t"),
            positive("bottom_area", "Area of one bottom chord.", "cm**2", "A_b"),
            Param(
                "compression",
                "Compression of the jib, at the centroid of the chords. Negative for tension.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="none",
            ),
            _moment(
                "vertical_moment",
                "Moment in the vertical plane. Positive when the top is in tension, as beyond a tie.",
                "M_v",
            ),
            optional_zero("horizontal_moment", "Moment in the horizontal plane, by amount.", "kN*m", "M_h", "none"),
            optional_zero("vertical_shear", "Vertical shear, by amount.", "kN", "V", "none"),
            optional_zero(
                "horizontal_shear",
                "Horizontal shear in the plane of the bottom chords, by amount.",
                "kN",
                "S_h",
                "none",
            ),
            optional_zero(
                "torsion", "Torsion about the middle between the bottom chords, by amount.", "kN*m", "T", "none"
            ),
            optional_zero(
                "side_advance", "Length along the jib that one side diagonal covers.", "m", "p_s", "upright bars"
            ),
            optional_zero(
                "bottom_advance", "Length along the jib that one bottom diagonal covers.", "m", "p_b", "square bars"
            ),
        ),
        outputs=(
            Output("top_chord", "Force of the top chord, tension positive.", "kN", "F_t"),
            Output("bottom_chord_low", "Lowest force of a bottom chord, compression negative.", "kN", "F_b1"),
            Output("bottom_chord_high", "Highest force of a bottom chord.", "kN", "F_b2"),
            Output("top_stress", "Stress of the top chord.", "MPa", "σ_t"),
            Output("bottom_stress", "Largest stress of a bottom chord by amount.", "MPa", "σ_b"),
            Output("side_face_shear", "Shear in the more loaded side face, along its slope.", "kN", "Q_s"),
            Output("side_diagonal", "Force of a diagonal there, by amount.", "kN", "D_s"),
            Output("bottom_face_shear", "Shear in the bottom face.", "kN", "Q_b"),
            Output("bottom_diagonal", "Force of a diagonal there, by amount.", "kN", "D_b"),
        ),
        formulas=(
            "F_t = M_v/h − N·A_t/(A_t + 2·A_b)",
            "F_b = −M_v/(2·h) − N·A_b/(A_t + 2·A_b) ∓ M_h/b",
            "σ_t = F_t/A_t, σ_b = max|F_b|/A_b",
            "l_s = √(h² + b²/4), Q_s = V·l_s/(2·h) + T·l_s/(b·h), Q_b = S_h + T/h",
            "D_s = Q_s·√(l_s² + p_s²)/l_s, D_b = Q_b·√(b² + p_b²)/b",
        ),
        assumptions=(
            "All bars have hinges at their ends, and the loads act at the joints.",
            "The top chord lies above the middle of the bottom chords. All three faces have bracing, so torsion runs around the closed section.",
            "Each force acts with the sign that adds to the others.",
        ),
        limitations=(
            "The bending of the bottom chords below the trolley wheels comes on top.",
            "The force that a diagonal adds to a chord within one panel is left out.",
            "Buckling of the chords, the diagonals and the whole jib are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5101", "mechanical/K-5003", "mechanical/K-2401"),
        formula=_formula,
    )
)
