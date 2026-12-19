"""mechanical/G-2403 — closely spaced built-up members, EN 1993-1-1 clause 6.4.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2403"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_CLOSE = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1, 6.4.4 (Closely spaced built-up members)",
    publisher="CEN",
    license_status="method_cited",
    section="6.4.4(1) to (3), Table 6.9, equation 6.75",
    note="Members with chords in contact or closely spaced and connected through packing plates (Figure 6.12), "
    "or star-battened angles connected by pairs of battens in two perpendicular planes (Figure 6.13), are checked "
    "for buckling as a single integral member (S_v = ∞) when the centre-to-centre spacing of interconnections "
    "does not exceed 15·i_min (Figure 6.12, bolted or welded) or 70·i_min (Figure 6.13, pairs of battens), i_min "
    "being the minimum radius of gyration of one chord or one angle. Battens carry the shear of 6.4.3.1(1). For "
    "unequal-leg angles (Figure 6.13) buckling about y-y may be verified with i_y = i0/1.15, i0 the minimum radius "
    "of gyration of the built-up member. Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2022 edition.",
)

LIMITS = {"packed": 15.0, "star_battened": 70.0}


def _formula(v, ctx):
    kind = v["member_type"]
    if kind not in LIMITS:
        raise CalcError(
            "invalid_value", "member_type must be packed or star_battened.", hint="Use 'packed' or 'star_battened'."
        )
    limit = LIMITS[kind] * v["chord_radius"]
    out = {"max_spacing": limit, "spacing_ratio": v["spacing"] / limit}
    if out["spacing_ratio"] > 1.0 + 1e-9:
        ctx.warn(
            "spacing_too_large",
            f"Spacing {v['spacing']:.0f} mm exceeds {limit:.0f} mm: the member cannot be treated as one integral "
            "member; use 6.4.2 or 6.4.3 (G-2401, G-2402).",
        )
    if v["unequal_angles"] == "yes":
        if kind != "star_battened":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: equation 6.75 applies to unequal-leg star-battened angles (Figure 6.13). "
                "No result is returned.",
                hint="Set unequal_angles to no, or member_type to star_battened.",
            )
        if v["member_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: member_radius (i0) is needed for unequal-leg angles. No result is returned.",
                hint="Give the minimum radius of gyration of the built-up member.",
            )
        out["radius_y"] = v["member_radius"] / 1.15
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closely spaced built-up members: interconnection spacing (EN 1993-1-1 6.4.4)",
        version="1.0.0",
        summary=(
            "Checks whether back-to-back or star-battened built-up members may be designed as one integral member "
            "by EN 1993-1-1 6.4.4: interconnections at most 15·i_min apart for packed members connected by bolts "
            "or welds, or 70·i_min for star-battened angles with pairs of battens. For unequal-leg star-battened "
            "angles it also gives i_y = i0/1.15 (6.75)."
        ),
        keywords=(
            "EN 1993-1-1 6.4.4",
            "closely spaced built-up member",
            "back-to-back angles",
            "packing plates",
            "star battened angles",
            "interconnection spacing",
            "15 imin",
            "欧标",
            "双角钢",
            "填板间距",
            "十字形组合角钢",
            "密排组合构件",
        ),
        inputs=(
            Param(
                "member_type",
                "packed: chords in contact or close, connected through packing plates by bolts or welds (Figure "
                "6.12); star_battened: angles connected by pairs of battens in two perpendicular planes (Figure 6.13).",
                kind="choice",
                choices=("packed", "star_battened"),
            ),
            Param(
                "chord_radius",
                "Minimum radius of gyration of one chord or one angle.",
                unit="mm",
                symbol="i_min",
                **_POS,
            ),
            Param("spacing", "Centre-to-centre distance of interconnections.", unit="mm", symbol="s", **_POS),
            Param(
                "unequal_angles",
                "Star-battened unequal-leg angles?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="equal-leg angles or other sections",
            ),
            Param(
                "member_radius",
                "Minimum radius of gyration of the built-up member (unequal angles).",
                unit="mm",
                symbol="i_0",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("max_spacing", "Largest spacing of interconnections, 15·i_min or 70·i_min.", "mm", "s_max"),
            Output("spacing_ratio", "s/s_max.", "1"),
            Output("radius_y", "i_y = i0/1.15 for unequal-leg star-battened angles (6.75).", "mm", "i_y"),
        ),
        formulas=(
            "packed (Figure 6.12): s ≤ 15·i_min",
            "star battened (Figure 6.13): s ≤ 70·i_min",
            "unequal-leg angles: i_y = i0/1.15",
        ),
        assumptions=("When the spacing is met, the member is checked for buckling as one integral member (S_v = ∞).",),
        limitations=(
            "The buckling check of the integral member itself is G-2202; the battens' shear follows 6.4.3.1(1).",
            "Follows EN 1993-1-1:2005; clause numbers and some rules differ in the 2022 edition.",
        ),
        sources=(EN_CLOSE,),
        related=("mechanical/G-2401", "mechanical/G-2402", "mechanical/G-2202", "mechanical/G-2408"),
        formula=_formula,
    )
)
