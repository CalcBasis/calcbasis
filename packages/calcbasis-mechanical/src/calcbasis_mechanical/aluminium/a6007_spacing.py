"""mechanical/A-6007 — spacing and edge distances of bolts and rivets in aluminium (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, choice, gb50429, positive

CALC_ID = "mechanical/A-6007"


def _formula(v, ctx):
    hole, plate = v["hole_diameter"], v["thickness"]
    base = min(14.0 * plate, 200.0)
    along = base
    if v["member"] == "tension":
        along = base if v["row"] == "outer" else 2.0 * base
        if v["exposure"] == "sheltered":
            along *= 1.5
    edge = 4.0 * plate + 40.0 if v["exposure"] == "exposed" else max(12.0 * plate, 150.0)
    out = {
        "least_spacing": 2.5 * hole,
        "largest_spacing_along": along,
        "largest_spacing_across": base,
        "least_end_distance": 2.0 * hole,
        "least_edge_distance": 1.5 * hole,
        "largest_edge_distance": edge,
    }
    checks = (
        ("spacing_along", 2.5 * hole, along),
        ("spacing_across", 2.5 * hole, base),
        ("end_distance", 2.0 * hole, edge),
        ("edge_distance", 1.5 * hole, edge),
    )
    failed = given = 0
    for name, least, most in checks:
        if v[name] is None:
            continue
        given += 1
        if v[name] < least * (1.0 - EPS):
            failed += 1
            ctx.warn(f"{name}_too_small", f"{name} is below {least:.1f} mm.")
        elif v[name] > most * (1.0 + EPS):
            failed += 1
            ctx.warn(f"{name}_too_large", f"{name} is above {most:.1f} mm.")
    if given:
        out["failed_checks"] = float(failed)
    if 2.5 * hole > base:
        ctx.warn("plate_too_thin", "The least spacing is above the largest one: the plate is too thin for this hole.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spacing of bolts and rivets in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Least and largest spacing, end and edge distances of bolts and rivets in aluminium parts by GB 50429-2007, "
            "with a check of your own layout."
        ),
        keywords=(
            "bolt spacing aluminium plate",
            "rivet pitch aluminum edge distance",
            "minimum edge distance aluminium",
            "铝合金 螺栓 铆钉 间距",
            "铝板 螺栓 边距 端距",
            "铆钉 容许距离 铝合金",
        ),
        inputs=(
            positive("hole_diameter", "Diameter of the hole.", "mm", "d_0"),
            positive("thickness", "Thickness of the thinner outer plate.", "mm", "t"),
            choice("member", "Force in the member.", "compression", "tension"),
            choice(
                "row",
                "Row along the force, for a member in tension.",
                "outer",
                "inner",
                default="outer",
                default_reason="The tighter limit.",
            ),
            choice(
                "exposure", "exposed to the weather or to corrosion, or sheltered from both.", "exposed", "sheltered"
            ),
            positive("spacing_along", "Your spacing along the force.", "mm", "s_1", required=False),
            positive("spacing_across", "Your spacing across the force.", "mm", "s_2", required=False),
            positive("end_distance", "Your distance to the end, along the force.", "mm", "e_1", required=False),
            positive("edge_distance", "Your distance to the edge, across the force.", "mm", "e_2", required=False),
        ),
        outputs=(
            Output("least_spacing", "Least spacing in any direction.", "mm", "s_min"),
            Output("largest_spacing_along", "Largest spacing along the force.", "mm", "s_1max"),
            Output("largest_spacing_across", "Largest spacing across the force.", "mm", "s_2max"),
            Output("least_end_distance", "Least distance to the end, along the force.", "mm", "e_1min"),
            Output("least_edge_distance", "Least distance to the edge, across the force.", "mm", "e_2min"),
            Output("largest_edge_distance", "Largest distance to the end or edge.", "mm", "e_max"),
            Output("failed_checks", "Number of your distances outside the limits.", "1", "n_f"),
        ),
        formulas=(
            "s_min = 2.5·d_0, e_1min = 2·d_0, e_2min = 1.5·d_0",
            "s_0 = min(14·t, 200 mm), s_2max = s_0",
            "s_1max = s_0 in compression, m·s_0 in tension",
            "m = 1 (outer row), 2 (inner row), each times 1.5 if sheltered",
            "e_max = 4·t + 40 mm if exposed, max(12·t, 150 mm) if sheltered",
        ),
        assumptions=("Distances count between the centres of the holes.",),
        limitations=(
            GB_NOTE,
            "At least two bolts or rivets belong at each end of a member (10.2.4).",
            "Larger distances than the least ones can be needed to turn a spanner or set a rivet.",
        ),
        sources=(gb50429("10.2.1, figure 10.2.1 and table 10.2.1", "Allowed distances."),),
        related=("mechanical/A-6001", "mechanical/A-6008", "mechanical/B-601"),
        formula=_formula,
    )
)
