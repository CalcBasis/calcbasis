"""mechanical/G-2307 — GB 50017 allowable slenderness of compression and tension members."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2307"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.4.6 with Table 7.4.6, and 7.4.7 with Table 7.4.7",
    note="Recommended upper limits on slenderness. Compression: 150 for columns and struts of trusses and "
    "monitors, and for column lacing and column bracing below crane girders; 200 for other bracing and for "
    "members that only shorten the effective length of compression members; 200 for any of these loaded to "
    "no more than half its resistance; 120 for compression chords, end struts and dynamically loaded "
    "compression web members of trusses spanning 60 m or more. Tension: Table 7.4.7 by member and "
    "structure, with the separate limits of items 2 to 5. Method cited; text not reproduced. Checked "
    "against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

COMPRESSION = {
    "column_or_truss_strut": 150.0,
    "lacing_or_bracing_below_crane": 150.0,
    "bracing": 200.0,
    "restraint_member": 200.0,
    "long_span_truss_strut": 120.0,
}
STRUCTURES = ("general", "chord_supporting_webs", "heavy_crane_building", "direct_dynamic")
TENSION = {
    "truss_member": (350.0, 250.0, 250.0, 250.0),
    "bracing_below_crane": (300.0, None, 200.0, None),
    "other_tie": (400.0, None, 350.0, None),
}
MEMBERS = tuple(COMPRESSION) + tuple(TENSION)
YES_NO = ("no", "yes")


def allowable(member: str, structure: str, low_load: bool, flags: dict) -> float:
    """Allowable slenderness; flags are the yes/no items of clause 7.4.7."""
    if member in COMPRESSION:
        limit = COMPRESSION[member]
        if low_load and member != "long_span_truss_strut":
            limit = 200.0
        return limit
    limit = TENSION[member][STRUCTURES.index(structure)]
    if limit is None:
        raise CalcError(
            "out_of_scope",
            f"Table 7.4.7 has no value for {member.replace('_', ' ')} in the column {structure.replace('_', ' ')}.",
            hint="Choose the structure column that fits, or a different member kind.",
        )
    if flags["crane_truss_bottom_chord"]:
        limit = min(limit, 200.0)
    if flags["hard_hook_crane"]:
        limit = min(limit, 300.0)
    if flags["compression_under_wind"]:
        limit = min(limit, 250.0)
    if flags["long_span"]:
        limit = min(limit, 250.0 if structure == "direct_dynamic" else 300.0)
    return limit


def _formula(v, ctx):
    member = v["member"]
    flags = {
        k: v[k] == "yes" for k in ("crane_truss_bottom_chord", "hard_hook_crane", "compression_under_wind", "long_span")
    }
    limit = allowable(member, v["structure"], v["low_load"] == "yes", flags)
    if member in COMPRESSION and any(flags.values()):
        ctx.warn("flags_ignored", "The crane, wind and long-span options apply to tension members only.")
    if member in TENSION and v["low_load"] == "yes":
        ctx.warn("low_load_ignored", "The relaxation for lightly loaded members applies to compression members only.")
    out = {"allowable_slenderness": limit}
    if v["slenderness"] is not None:
        out["utilization"] = v["slenderness"] / limit
        if out["utilization"] > 1.0:
            ctx.warn("limit_exceeded", f"The slenderness {v['slenderness']:.4g} exceeds the allowable {limit:.0f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable slenderness of compression and tension members (GB 50017)",
        version="1.0.0",
        summary=(
            "Recommended maximum slenderness of an axially loaded steel member by its role and the kind of "
            "structure, GB 50017 clauses 7.4.6 (compression, Table 7.4.6) and 7.4.7 (tension, Table 7.4.7), "
            "with the member's slenderness compared against it."
        ),
        keywords=(
            "GB 50017 allowable slenderness",
            "maximum slenderness ratio compression member",
            "tension member slenderness limit",
            "bracing slenderness limit",
            "容许长细比",
            "受压构件容许长细比",
            "受拉构件容许长细比",
            "支撑长细比限值",
        ),
        inputs=(
            Param(
                "member",
                "Compression: column_or_truss_strut, lacing_or_bracing_below_crane, bracing, restraint_member "
                "(only shortens the effective length of compression members), long_span_truss_strut "
                "(compression chord, end strut or dynamically loaded compression web member of a truss "
                "spanning 60 m or more). Tension: truss_member, bracing_below_crane, other_tie (ties, "
                "bracing and struts other than pretensioned round bars).",
                kind="choice",
                choices=MEMBERS,
            ),
            Param(
                "structure",
                "For tension members, the column of Table 7.4.7: general (static or indirect dynamic load), "
                "chord_supporting_webs, heavy_crane_building, or direct_dynamic.",
                kind="choice",
                choices=STRUCTURES,
                default="general",
                default_reason="Ordinary building structure under static load.",
            ),
            Param(
                "low_load",
                "Compression member whose design force is not more than 50 % of its resistance.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="No relaxation unless stated.",
            ),
            Param(
                "crane_truss_bottom_chord",
                "Tension: bottom chord of a crane truss of medium or heavy duty.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="Not a crane truss chord unless stated.",
            ),
            Param(
                "hard_hook_crane",
                "Tension: bracing in a building with hard-hook cranes (clamp or rigid rake).",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="No hard-hook crane unless stated.",
            ),
            Param(
                "compression_under_wind",
                "Tension member that goes into compression under permanent load with wind.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="Stays in tension unless stated.",
            ),
            Param(
                "long_span",
                "Tension chord or web member of a truss spanning 60 m or more.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="Span below 60 m unless stated.",
            ),
            Param("slenderness", "Slenderness of the member, to compare.", symbol="λ", required=False, **_POS),
        ),
        outputs=(
            Output("allowable_slenderness", "Allowable slenderness.", "1", "[λ]"),
            Output("utilization", "λ/[λ], when λ is given.", "1", "λ/[λ]"),
        ),
        formulas=(
            "compression: [λ] = 150 (columns, truss struts, lacing, bracing below crane girders) or 200 (bracing, restraint members)",
            "compression, N ≤ 50 % of resistance: [λ] = 200; trusses of 60 m span or more: [λ] = 120",
            "tension, truss members: [λ] = 350, 250, 250, 250 by structure column",
            "tension, bracing below crane girders: [λ] = 300 or 200; other ties: 400 or 350",
            "tension extras: crane truss bottom chord 200; hard-hook crane bracing 300; compression under wind 250; span ≥ 60 m: 300, or 250 under direct dynamic load",
            "λ ≤ [λ]",
        ),
        assumptions=(
            "Where several tension limits apply the lowest is used.",
            "The 120 limit for long-span trusses is not relaxed for lightly loaded members.",
        ),
        limitations=(
            "The limits are recommendations of the standard for stiffness in service, transport and erection; "
            "they are not strength checks.",
            "For the slenderness itself: torsion may be ignored; single angles use the minimum radius of "
            "gyration, except crossed members out of plane, which may use the axis parallel to a leg.",
            "Tension members under static load may be checked in the vertical plane only, except chords that "
            "support web members out of plane.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2308", "mechanical/G-2309", "mechanical/G-2302"),
        formula=_formula,
    )
)
