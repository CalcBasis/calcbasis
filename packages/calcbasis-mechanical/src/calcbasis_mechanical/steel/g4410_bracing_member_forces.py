"""mechanical/G-4410 — member forces in a vertical or roof bracing panel under a horizontal force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4410"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Statics of a pin-jointed bracing panel (method of joints and sections)",
    license_status="public_domain",
    note="A horizontal force H applied at the top of a braced panel of width b and height h is carried by the "
    "diagonal(s) in proportion to 1/cos θ, and its overturning moment H·h by a couple of forces H·h/b in the two "
    "columns (or chords).",
)

# pattern -> (number of diagonals sharing the shear, half-bay diagonals)
PATTERNS = {
    "single_diagonal": (1, False),
    "x_tension_only": (1, False),
    "x_tension_compression": (2, False),
    "chevron": (2, True),
}


def _formula(v, ctx):
    force = v["wind_force"] + v["stability_force"]
    width, height = v["bay_width"], v["height"]
    share, half = PATTERNS[v["pattern"]]
    run = width / 2.0 if half else width
    length = math.hypot(run, height)
    cosine = run / length
    diagonal = force / (share * cosine)
    out = {
        "diagonal_force": diagonal,
        "column_force": force * height / width,
        "strut_force": force,
        "total_force": force,
        "diagonal_length": length,
        "diagonal_angle": math.degrees(math.atan2(height, run)),
    }
    if out["diagonal_angle"] > 60.0 or out["diagonal_angle"] < 30.0:
        ctx.warn(
            "inefficient_brace_angle",
            f"The diagonal is at {out['diagonal_angle']:.0f}° to the horizontal; bracing works best between about "
            "30° and 60°.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Member forces in a bracing panel under a horizontal force",
        version="1.0.0",
        summary=(
            "Axial forces in the members of one braced panel (column bracing between two columns, or a roof "
            "bracing panel between two chords) that carries a horizontal force at its top: the diagonal force "
            "H/(n·cos θ), the force in the horizontal strut, and the push-pull forces H·h/b in the columns from "
            "overturning. The horizontal force is the wind (or other lateral) force plus any stability force "
            "from the members the bracing restrains. Covers a single diagonal, tension-only X bracing, X bracing "
            "with both diagonals working, and chevron (inverted V) bracing."
        ),
        keywords=(
            "bracing force",
            "X bracing",
            "cross bracing",
            "chevron bracing",
            "diagonal brace force",
            "vertical bracing",
            "roof bracing",
            "tension-only bracing",
            "柱间支撑内力",
            "屋面水平支撑",
            "交叉支撑",
            "人字形支撑",
            "支撑斜杆轴力",
        ),
        inputs=(
            Param(
                "pattern",
                "single_diagonal: one diagonal across the bay. x_tension_only: X bracing of slender rods or "
                "angles, where only the diagonal in tension works. x_tension_compression: X bracing with both "
                "diagonals sharing the shear equally. chevron: two diagonals meeting at the middle of the beam.",
                kind="choice",
                choices=tuple(PATTERNS),
            ),
            Param(
                "wind_force",
                "Horizontal force at the top of the panel from wind or other lateral load (design value).",
                unit="kN",
                symbol="H_w",
                hard_min=0.0,
            ),
            Param(
                "bay_width",
                "Width of the braced bay, between column (or chord) centre lines.",
                unit="m",
                symbol="b",
                **_POS,
            ),
            Param("height", "Height of the panel (or panel length for roof bracing).", unit="m", symbol="h", **_POS),
            Param(
                "stability_force",
                "Stabilizing force from the members the bracing restrains, for example from G-4405 (EN 1993) or "
                "G-4401 (AISC), added to the wind force.",
                unit="kN",
                symbol="H_s",
                default=0.0,
                default_reason="no stability force added",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("diagonal_force", "Axial force in each working diagonal.", "kN", "N_d"),
            Output(
                "column_force",
                "Axial force in each column from overturning: tension in one, compression in the other.",
                "kN",
                "N_c",
            ),
            Output(
                "strut_force", "Axial force in the horizontal strut that brings the force to the panel.", "kN", "N_s"
            ),
            Output("total_force", "Wind force plus stability force.", "kN", "H", intermediate=True),
            Output("diagonal_length", "Length of a diagonal.", "m", "L_d", intermediate=True),
            Output("diagonal_angle", "Angle of the diagonal to the horizontal.", "deg", "θ", intermediate=True),
        ),
        formulas=(
            "H = H_w + H_s",
            "N_d = H/(n·cos θ),   n = 1 (single diagonal, tension-only X) or 2 (X with both diagonals, chevron)",
            "cos θ = b/√(b² + h²);   chevron: cos θ = (b/2)/√((b/2)² + h²)",
            "N_c = H·h/b",
        ),
        assumptions=(
            "Pin-jointed members; the horizontal force enters at the top of the panel.",
            "In X bracing with both diagonals working and in chevron bracing, one diagonal is in tension and the "
            "other in compression with equal forces.",
        ),
        limitations=(
            "One panel and one storey. For several storeys, apply the accumulated shear storey by storey and "
            "add the column forces from the storeys above.",
            "Gravity load in the columns, and the unbalanced force on the beam of a chevron brace after the "
            "compression diagonal buckles, are not included.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-4405", "mechanical/G-4401", "mechanical/G-4307"),
        formula=_formula,
    )
)
