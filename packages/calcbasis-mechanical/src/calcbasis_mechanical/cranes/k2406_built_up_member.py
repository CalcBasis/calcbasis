"""mechanical/K-2406 — laced or battened compression member of a crane (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, STATICS, is807, positive

CALC_ID = "mechanical/K-2406"


def _formula(v, ctx):
    distance, panel, planes = v["chord_distance"], v["panel_length"], v["planes"]
    chord = 1e2 * v["chord_area"]
    area = 2.0 * chord
    radius = math.hypot(v["chord_radius_parallel"], distance / 2.0)
    whole = 1e3 * v["buckling_length"] / radius
    least = v["chord_least_radius"]
    local = panel / least
    sideways = area * v["allowable_compression"] / 80.0
    result = {"radius_of_gyration": radius, "whole_slenderness": whole, "chord_slenderness": local}
    if v["connection"] == "lacing":
        if v["diagonal_area"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: lacing needs diagonal_area.", hint="Enter the area of one diagonal."
            )
        diagonal = math.hypot(distance, panel)
        extra = math.pi * math.sqrt(area / (planes * 1e2 * v["diagonal_area"]) * diagonal**3 / (panel * distance**2))
        force = sideways / (planes * distance / diagonal)
        result |= {
            "diagonal_length": diagonal,
            "diagonal_force": 1e-3 * force,
            "diagonal_stress": force / (1e2 * v["diagonal_area"]),
        }
    else:
        extra = local
        sideways *= max(1.0, distance / (20.0 * least))
        plate = sideways * panel / (planes * distance)
        result |= {"batten_shear": 1e-3 * plate, "batten_moment": 1e-6 * plate * distance / 2.0}
    together = math.hypot(whole, extra)
    if local > together:
        ctx.warn("chord_governs", "One chord between the connections is more slender than the whole member.")
    return result | {
        "slenderness": together,
        "connection_slenderness": extra,
        "shear_force": 1e-3 * sideways,
        "increase": together / whole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Built-up compression member of a crane: lacing and battens",
        version="1.0.0",
        summary="Slenderness of a compression member made of two chords with lacing or battens, and the shear force, diagonal force and batten forces for the connections, by IS 807.",
        keywords=(
            "built-up column crane",
            "laced member equivalent slenderness",
            "battened column shear force",
            "lattice boom chord lacing force",
            "A sigma / 80",
            "IS 807 17.5",
            "格构式构件 换算长细比",
            "缀条 缀板 剪力",
            "起重机 臂架 格构柱",
        ),
        inputs=(
            positive("buckling_length", "Buckling length of the whole member.", "m", "l_k"),
            positive("chord_area", "Area of one chord.", "cm**2", "A_1"),
            positive("chord_distance", "Distance between the centres of the two chords.", "mm", "e"),
            positive(
                "chord_radius_parallel",
                "Radius of gyration of one chord about its own axis parallel to the free axis.",
                "mm",
                "i_y",
            ),
            positive("chord_least_radius", "Smallest radius of gyration of one chord.", "mm", "i_1"),
            Param(
                "connection",
                "Diagonals between the chords, or battens only.",
                kind="choice",
                choices=("lacing", "battens"),
                default="lacing",
                default_reason="usual for booms and masts",
            ),
            positive(
                "panel_length",
                "Distance between battens, or the length along the chord that one diagonal covers.",
                "mm",
                "l_1",
            ),
            positive("diagonal_area", "Area of one diagonal.", "cm**2", "A_d", required=False),
            Param(
                "planes",
                "Number of parallel planes of lacing or battens.",
                unit="1",
                symbol="z",
                whole=True,
                default=2,
                default_reason="front and back",
                hard_min=1,
                hard_max=4,
            ),
            positive(
                "allowable_compression", "Allowable compression of the chords, without buckling factor.", "MPa", "σ_ca"
            ),
        ),
        outputs=(
            Output("slenderness", "Slenderness for the buckling check of the whole member.", "1", "λ_i"),
            Output("whole_slenderness", "Slenderness as if the chords were one piece.", "1", "λ"),
            Output("connection_slenderness", "Part from the soft connection.", "1", "λ_1"),
            Output("increase", "Factor on the slenderness by the connection.", "1", "κ"),
            Output("chord_slenderness", "Slenderness of one chord between the connections.", "1", "λ_c"),
            Output("radius_of_gyration", "Radius of gyration of both chords together.", "mm", "i"),
            Output("shear_force", "Shear force for the lacing or battens.", "kN", "F_t"),
            Output("diagonal_length", "Length of a diagonal.", "mm", "d"),
            Output("diagonal_force", "Force in one diagonal.", "kN", "D"),
            Output("diagonal_stress", "Stress in the diagonal, without buckling factor.", "MPa", "σ_D"),
            Output("batten_shear", "Shear force in one batten.", "kN", "T"),
            Output("batten_moment", "Moment at the end of a batten, at the chord axis.", "kN*m", "M_T"),
        ),
        formulas=(
            "i = √(i_y² + e²/4), λ = l_k/i, λ_c = l_1/i_1",
            "λ_1 = π·√(2·A_1/(z·A_d)·d³/(l_1·e²)) for lacing, d = √(e² + l_1²); λ_1 = l_1/i_1 for battens",
            "λ_i = √(λ² + λ_1²), κ = λ_i/λ",
            "F_t = 2·A_1·σ_ca/80, for battens times e/(20·i_1) if this is above 1",
            "D = F_t·d/(z·e), σ_D = D/A_d",
            "T = F_t·l_1/(z·e), M_T = T·e/2",
        ),
        assumptions=(
            "Two equal chords. The member buckles about the axis that does not cut the chords.",
            "Pinned joints for lacing. For battens the points of zero moment lie halfway between them.",
        ),
        limitations=(
            INDIAN,
            "The formula for lacing is printed with errors in IS 807. The page uses the form that follows from the stretch of the diagonals.",
            "The slenderness only starts the check. Get the buckling factor for it and check the member, then one chord with its own slenderness.",
            "The diagonals also need a buckling check, and all welds must carry the forces shown.",
            "Members with four chords need this check in both directions, with two chords counted as one.",
        ),
        sources=(
            is807("17.5, 17.6", "Equivalent slenderness and shear force of combined compression members."),
            STATICS,
        ),
        related=(
            "mechanical/K-2401",
            "mechanical/G-2401",
            "mechanical/G-2402",
        ),
        formula=_formula,
    )
)
