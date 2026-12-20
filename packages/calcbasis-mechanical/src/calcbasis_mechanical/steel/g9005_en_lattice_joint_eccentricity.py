"""mechanical/G-9005 — moments from joint eccentricity in lattice girders, EN 1993-1-8 5.1.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9005"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_515 = Source(
    title="EN 1993-1-8:2005, Eurocode 3, Design of steel structures, Part 1-8: Design of joints, 5.1.5",
    publisher="CEN",
    license_status="method_cited",
    section="5.1.5 (3) to (7), formulas (5.1a) and (5.1b), Table 5.3",
    note="Secondary moments from joint rotational stiffness may be neglected when the joint geometry is within "
    "the validity range of chapter 7 and the ratio of system length to member depth in the plane of the girder is "
    "at least 6 for buildings, and the eccentricity is within −0.55d_0 ≤ e ≤ 0.25d_0 (circular chords, 5.1a) or "
    "−0.55h_0 ≤ e ≤ 0.25h_0 (5.1b). Within the limits, eccentricity moments may be neglected for tension chords, "
    "braces and joints but are taken in the compression chord, shared between the chord members on each side by "
    "their stiffness I/L. Outside the limits they are taken in joints and members, shared between all members "
    "meeting at the joint by I/L. Method cited; text not reproduced. Checked against a public copy of "
    "EN 1993-1-8:2005 (PDF pages 52 to 53) on 2026-12-20.",
)
OWN = Source(
    title="CalcBasis note on the joint moment",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="The joint moment is taken as M = ΔN_0·|e|, where ΔN_0 is the difference of the chord forces either side "
    "of the joint (equal to the sum of the brace force components along the chord), acting at the eccentricity "
    "between the brace intersection and the chord axis. This follows from statics; EN 1993-1-8 gives the sharing "
    "rule but not this expression.",
)


def _formula(v, ctx):
    d0, e = v["chord_depth"], v["eccentricity"]
    ratio = e / d0
    within = -0.55 <= ratio <= 0.25
    m = v["chord_force_difference"] * abs(e) / 1000.0
    out = {"eccentricity_ratio": ratio, "within_limits": 1.0 if within else 0.0, "joint_moment": m}
    if v["length_to_depth_ratio"] is not None:
        secondary = v["length_to_depth_ratio"] >= 6.0
        out["secondary_moments_neglected"] = 1.0 if secondary else 0.0
        if not secondary:
            ctx.warn("short_members", "L/h < 6: secondary moments from joint stiffness should be considered.")
    k1 = v["chord_inertia_1"] / v["chord_length_1"]
    k2 = v["chord_inertia_2"] / v["chord_length_2"]
    braces = []
    for i in (1, 2):
        inertia, length = v[f"brace_inertia_{i}"], v[f"brace_length_{i}"]
        if (inertia is None) != (length is None):
            raise CalcError(
                "missing_input",
                f"Brace {i} needs both its moment of inertia and its length.",
                hint=f"Enter brace_inertia_{i} and brace_length_{i}, or neither.",
            )
        if inertia is not None:
            braces.append(inertia / length)
    if within:
        total = k1 + k2
        out["chord_moment_1"] = m * k1 / total
        out["chord_moment_2"] = m * k2 / total
        if braces:
            ctx.warn(
                "braces_unused", "Within the limits the braces take no eccentricity moment; brace data were not used."
            )
    else:
        ctx.warn(
            "outside_limits", "The eccentricity is outside (5.1a)/(5.1b): the moment goes to the joint and all members."
        )
        if not braces:
            raise CalcError(
                "missing_input",
                "Outside the limits the moment is shared with the braces, which need I and L.",
                hint="Enter brace_inertia_1 and brace_length_1 (and brace 2 if present).",
            )
        total = k1 + k2 + sum(braces)
        out["chord_moment_1"] = m * k1 / total
        out["chord_moment_2"] = m * k2 / total
        for i, k in enumerate(braces, start=1):
            out[f"brace_moment_{i}"] = m * k / total
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moments from joint eccentricity in lattice girders (EN 1993-1-8)",
        version="1.0.0",
        summary=(
            "Checks the joint eccentricity of a lattice girder against the EN 1993-1-8 5.1.5 limits and the "
            "length-to-depth ratio for neglecting secondary moments, and shares the eccentricity moment between "
            "the compression chord members, or between all members when outside the limits, by I/L."
        ),
        keywords=(
            "EN 1993-1-8 5.1.5 joint eccentricity lattice girder",
            "eccentricity limits −0.55 d0 0.25 d0",
            "truss joint eccentricity moment distribution I/L",
            "secondary moments lattice girder L/h 6",
            "欧标 桁架节点偏心 弯矩",
            "节点偏心 限值 −0.55d0 0.25d0",
            "桁架 偏心弯矩 按刚度分配",
        ),
        inputs=(
            Param(
                "chord_depth",
                "Chord diameter d_0 or depth h_0 in the plane of the girder.",
                unit="mm",
                symbol="d_0",
                **_POS,
            ),
            Param(
                "eccentricity",
                "Eccentricity e of the brace intersection from the chord axis (positive away from the braces, "
                "negative towards them, as in figure 5.3).",
                unit="mm",
                symbol="e",
            ),
            Param(
                "chord_force_difference",
                "Difference ΔN_0 of the chord forces either side of the joint.",
                unit="kN",
                symbol="ΔN_0",
                hard_min=0.0,
            ),
            Param("chord_inertia_1", "Moment of inertia of chord member 1.", unit="mm^4", **_POS),
            Param("chord_length_1", "System length of chord member 1.", unit="mm", **_POS),
            Param("chord_inertia_2", "Moment of inertia of chord member 2.", unit="mm^4", **_POS),
            Param("chord_length_2", "System length of chord member 2.", unit="mm", **_POS),
            Param("brace_inertia_1", "Moment of inertia of brace 1.", unit="mm^4", required=False, **_POS),
            Param("brace_length_1", "System length of brace 1.", unit="mm", required=False, **_POS),
            Param("brace_inertia_2", "Moment of inertia of brace 2.", unit="mm^4", required=False, **_POS),
            Param("brace_length_2", "System length of brace 2.", unit="mm", required=False, **_POS),
            Param(
                "length_to_depth_ratio",
                "Smallest ratio of member system length to its depth in the plane of the girder.",
                unit="1",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("eccentricity_ratio", "e/d_0 (or e/h_0).", "1"),
            Output("within_limits", "1 if −0.55 ≤ e/d_0 ≤ 0.25, else 0.", "1"),
            Output("secondary_moments_neglected", "1 if L/h ≥ 6, else 0.", "1"),
            Output("joint_moment", "Eccentricity moment ΔN_0·|e|.", "kN*m", "M_e"),
            Output("chord_moment_1", "Share of chord member 1.", "kN*m"),
            Output("chord_moment_2", "Share of chord member 2.", "kN*m"),
            Output("brace_moment_1", "Share of brace 1 (outside the limits).", "kN*m"),
            Output("brace_moment_2", "Share of brace 2 (outside the limits).", "kN*m"),
        ),
        formulas=(
            "−0.55d_0 ≤ e ≤ 0.25d_0 (5.1a), −0.55h_0 ≤ e ≤ 0.25h_0 (5.1b); L/h ≥ 6",
            "M_e = ΔN_0·|e|   (statics)",
            "within: M_i = M_e·(I_i/L_i)/Σ(I/L) over the two compression chord members",
            "outside: M_i = M_e·(I_i/L_i)/Σ(I/L) over all members at the joint",
        ),
        assumptions=(
            "Joint geometry is within the validity range of EN 1993-1-8 chapter 7.",
            "Within the limits the chord is the compression chord; tension chords need not take the moment.",
        ),
        limitations=(
            "Moments from transverse loads between panel points (5.1.5(4)) are not included.",
            "Effects of the chord moment on the joint factors k_m, k_n, k_p (5.1.5(8)) are left to the joint check.",
            "GB 50017 secondary moments of trusses (8.5) are in mechanical/G-4208.",
        ),
        sources=(EN_515, OWN),
        related=("mechanical/G-4208", "mechanical/G-9004"),
        formula=_formula,
    )
)
