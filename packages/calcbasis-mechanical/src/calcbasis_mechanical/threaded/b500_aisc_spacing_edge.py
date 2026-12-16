"""mechanical/B-500 — AISC 360 minimum spacing, minimum edge distance and maximum spacing and edge distance (J3.3 to J3.5)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-500"

AISC_J3 = Source(
    title="ANSI/AISC 360-16 Specification for Structural Steel Buildings, J3.3 minimum spacing, J3.4 minimum edge "
    "distance (table J3.4), J3.5 maximum spacing and edge distance (with table J3.5 edge distance increments)",
    publisher="AISC",
    year=2016,
    license_status="method_cited",
    note="Rules restated in our own words and the edge distances entered as data. Tables J3.4 and J3.5 were "
    "compared with their reproduction from the AISC Steel Construction Manual, 15th edition, on Engineering "
    "Express; J3.3 and J3.5 with the equivalent clauses 510.3.3 and 510.3.5 of the Philippine structural code "
    "NSCP 2015 (based on AISC 360). Not compared with the specification itself.",
)

# bolt diameter [in]: minimum edge distance from the centre of a standard hole [in]
EDGE = ((0.5, 0.75), (0.625, 0.875), (0.75, 1.0), (0.875, 1.125), (1.0, 1.25), (1.125, 1.5), (1.25, 1.625))
HOLES = ("standard", "oversized", "short_slot_perpendicular", "long_slot_perpendicular", "slot_parallel")


def increment(d: float, hole: str) -> float:
    """Edge distance increment C2 [in] of table J3.5."""
    if hole == "standard" or hole == "slot_parallel":
        return 0.0
    if hole == "long_slot_perpendicular":
        return 0.75 * d
    if d <= 0.875 + 1e-9:
        return 1.0 / 16.0 if hole == "oversized" else 1.0 / 8.0
    if d <= 1.0 + 1e-9:
        return 1.0 / 8.0
    return 1.0 / 8.0 if hole == "oversized" else 3.0 / 16.0


def _formula(v, ctx):
    d, t = v["bolt_diameter"], v["plate_thickness"]
    row = next((e for size, e in EDGE if abs(size - d) <= 1e-6), None)
    if row is None:
        if d > 1.25 + 1e-9:
            row = 1.25 * d
        else:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: table J3.4 lists 1/2, 5/8, 3/4, 7/8, 1, 1-1/8 and 1-1/4 in bolts and larger ones; "
                f"{d:g} in is not one of them.",
                hint="Use a standard bolt diameter in inches; metric bolts follow table J3.4M, which is not included.",
            )
    c2 = increment(d, v["hole_type"])
    out = {
        "min_spacing": 8.0 / 3.0 * d,
        "preferred_spacing": 3.0 * d,
        "min_edge_distance_standard": row,
        "edge_increment": c2,
        "min_edge_distance": row + c2,
        "max_edge_distance": min(12.0 * t, 6.0),
    }
    if v["steel"] == "weathering_unpainted":
        out["max_spacing"] = min(14.0 * t, 7.0)
    else:
        out["max_spacing"] = min(24.0 * t, 12.0)
    if out["max_spacing"] < out["min_spacing"] or out["max_edge_distance"] < out["min_edge_distance"]:
        ctx.warn(
            "limits_incompatible",
            "For this plate thickness and bolt diameter a maximum is smaller than the matching minimum: no "
            "layout satisfies both. Use a thicker plate or a smaller bolt.",
        )
    if v["hole_type"] == "long_slot_perpendicular":
        ctx.warn(
            "long_slot_reduction",
            "When the slot is shorter than the largest allowed, C2 may be reduced by half the difference between "
            "the largest and the actual slot length.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolt spacing and edge distance limits (AISC 360)",
        version="1.1.0",
        summary=(
            "Gives the AISC 360-16 limits for a bolt layout: minimum spacing 2-2/3 d (3 d preferred), minimum edge "
            "distance from table J3.4 plus the increment C2 of table J3.5 for oversized and slotted holes, maximum "
            "edge distance 12 t up to 6 in, and maximum spacing 24 t up to 12 in for painted or protected members "
            "or 14 t up to 7 in for unpainted weathering steel. Inch bolts."
        ),
        keywords=(
            "AISC J3.4",
            "minimum edge distance",
            "bolt spacing",
            "AISC 360",
            "C2 increment",
            "螺栓边距",
            "螺栓间距",
        ),
        inputs=(
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="inch",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_thickness",
                "Thickness t of the thinner connected part.",
                unit="inch",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_type",
                "Hole: standard; oversized; short_slot_perpendicular or long_slot_perpendicular (slot across the "
                "edge); slot_parallel (long axis parallel to the edge).",
                kind="choice",
                choices=HOLES,
                default="standard",
                default_reason="Standard holes are the usual case.",
            ),
            Param(
                "steel",
                "painted: painted, or unpainted and not subject to corrosion; weathering_unpainted: unpainted "
                "weathering steel exposed to atmospheric corrosion.",
                kind="choice",
                choices=("painted", "weathering_unpainted"),
            ),
        ),
        outputs=(
            Output("min_spacing", "Minimum centre-to-centre spacing 2-2/3 d.", "inch", "s_{min}"),
            Output("preferred_spacing", "Preferred spacing 3 d.", "inch", "s_{pref}"),
            Output(
                "min_edge_distance_standard",
                "Minimum edge distance for a standard hole (table J3.4).",
                "inch",
                "e_{min,std}",
            ),
            Output("edge_increment", "Edge distance increment C2 (table J3.5).", "inch", "C_2"),
            Output("min_edge_distance", "Minimum edge distance for the hole type.", "inch", "e_{min}"),
            Output("max_edge_distance", "Maximum distance from the centre to the nearest edge.", "inch", "e_{max}"),
            Output("max_spacing", "Maximum longitudinal spacing.", "inch", "s_{max}"),
        ),
        formulas=(
            "s_min = 2-2/3 d (preferred 3 d); e_min = table J3.4 + C2; bolts over 1-1/4 in: 1-1/4 d",
            "e_max = min(12 t, 6 in); s_max = min(24 t, 12 in) painted, min(14 t, 7 in) unpainted weathering steel",
        ),
        assumptions=("Spacing and edge distances measured to the centre of the hole.",),
        limitations=(
            "Smaller edge distances are allowed where the bearing and tearout checks are met (J3.10), but not less "
            "than one bolt diameter without approval; check bearing and tearout with mechanical/B-23.",
            "Inch bolts only; the metric table J3.4M is not included.",
            "Compared with reproductions of the tables, not with the specification itself.",
        ),
        sources=(AISC_J3,),
        related=("mechanical/B-23", "mechanical/B-22", "mechanical/B-403", "mechanical/B-601"),
        formula=_formula,
    )
)
