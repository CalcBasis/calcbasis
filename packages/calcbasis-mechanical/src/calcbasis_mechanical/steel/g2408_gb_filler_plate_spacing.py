"""mechanical/G-2408 — GB 50017 filler plates of double-angle and double-channel members."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2408"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.2.6",
    note="Double angles or double channels joined through filler plates may be designed as solid-web members "
    "when the fillers are not more than 40·i apart in compression members and 80·i in tension members, i "
    "being the radius of gyration of one component, with at least two fillers between lateral supports of "
    "a compression member; joined by ordinary bolts they are designed as lattice members. The number of "
    "fillers given here is arithmetic on those limits for equal spacing. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

LIMITS = {"compression": 40.0, "tension": 80.0}


def filler_count(force: str, length: float, radius: float) -> int:
    """Fewest equally spaced fillers within the length that keep every gap within the limit."""
    count = max(math.ceil(length / (LIMITS[force] * radius) - 1e-12) - 1, 0)
    return max(count, 2) if force == "compression" else count


def _formula(v, ctx):
    force, radius, length = v["member_force"], v["component_radius"], v["length"]
    limit = LIMITS[force] * radius
    count = filler_count(force, length, radius)
    out = {
        "maximum_spacing": limit,
        "minimum_fillers": count,
        "spacing_with_minimum": length / (count + 1),
    }
    if v["connection"] == "ordinary_bolts":
        ctx.warn(
            "lattice_member",
            "Joined with ordinary bolts the member is designed as a lattice (battened) member: use the "
            "equivalent slenderness of G-2404.",
        )
    if v["filler_spacing"] is not None:
        out["spacing_utilization"] = v["filler_spacing"] / limit
        if out["spacing_utilization"] > 1.0:
            ctx.warn("spacing_exceeded", f"The filler spacing exceeds {LIMITS[force]:.0f}·i = {limit:.4g} mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Filler plate spacing of double-angle and double-channel members (GB 50017)",
        version="1.0.0",
        summary=(
            "Largest spacing and smallest number of filler plates that let a double-angle or double-channel "
            "member be designed as one solid member, GB 50017 clause 7.2.6: 40 times the radius of gyration "
            "of one component in compression, 80 times in tension, and at least two fillers between lateral "
            "supports of a compression member."
        ),
        keywords=(
            "GB 50017 filler plate spacing",
            "double angle stitch plates",
            "double channel packing plates",
            "built-up member intermediate connectors",
            "填板间距",
            "双角钢填板",
            "双槽钢填板",
            "填板数量",
        ),
        inputs=(
            Param("member_force", "compression or tension.", kind="choice", choices=tuple(LIMITS)),
            Param(
                "component_radius",
                "Radius of gyration of one angle or channel: about its centroidal axis parallel to the filler "
                "for T-shaped or back-to-back sections; the minimum radius of one angle for a cruciform section.",
                unit="mm",
                symbol="i",
                **_POS,
            ),
            Param(
                "length",
                "Length to be divided: between lateral supports for a compression member, between end "
                "connections for a tension member.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "connection",
                "How the components are joined through the fillers: welded_or_friction_bolts, or ordinary_bolts.",
                kind="choice",
                choices=("welded_or_friction_bolts", "ordinary_bolts"),
                default="welded_or_friction_bolts",
                default_reason="The usual welded filler; ordinary bolts change the design model.",
            ),
            Param(
                "filler_spacing", "Actual filler spacing, to compare.", unit="mm", symbol="a", required=False, **_POS
            ),
        ),
        outputs=(
            Output("maximum_spacing", "Largest filler spacing.", "mm", "a_max"),
            Output("minimum_fillers", "Fewest fillers within the length at equal spacing.", "1", "n"),
            Output("spacing_with_minimum", "Spacing with that number of fillers.", "mm", "a_n"),
            Output("spacing_utilization", "Actual spacing divided by the limit.", "1", "a/a_max"),
        ),
        formulas=(
            "compression: a ≤ 40·i, and at least 2 fillers between lateral supports",
            "tension: a ≤ 80·i",
            "n = ⌈l/a_max⌉ − 1, a_n = l/(n + 1)",
        ),
        assumptions=("Fillers are equally spaced and the ends of the length are connected.",),
        limitations=(
            "The clause names ordinary bolts as the case to be designed as a lattice member; other "
            "connections are entered as welded_or_friction_bolts.",
            "Filler size and its welds or bolts are not designed here.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2404", "mechanical/G-2304", "mechanical/G-2302"),
        formula=_formula,
    )
)
