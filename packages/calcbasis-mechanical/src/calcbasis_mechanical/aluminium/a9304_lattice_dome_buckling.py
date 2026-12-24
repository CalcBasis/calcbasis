"""mechanical/A-9304 — overall buckling of single-layer lattice domes (mechanics)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import bad, load, passes, positive

CALC_ID = "mechanical/A-9304"


def _formula(v, ctx):
    young, area, inertia, bar, radius = (v[k] for k in ("youngs_modulus", "area", "inertia", "bar_length", "radius"))
    if bar >= radius:
        raise bad("The bars are longer than the radius of the dome.", "Check bar_length and radius.")
    membrane = 2.0 * young * area / (sqrt(3.0) * bar)
    bending = 3.0 * sqrt(3.0) * young * inertia / (4.0 * bar)
    critical = 4.0 * sqrt(membrane * bending) / radius**2 * 1.0e3
    wave = 2.0 * pi * (bending * radius**2 / membrane) ** 0.25
    allowed = critical * v["knockdown"] / v["safety_factor"]
    use = v["load"] / allowed
    if wave < 4.0 * bar:
        ctx.warn(
            "short_buckles",
            "The buckles are shorter than four bars. The dome does not act as an even shell; use a model of all bars.",
        )
    passes(ctx, use, "The dome")
    return {
        "utilization": use,
        "allowable_load": allowed,
        "critical_load": critical,
        "bar_force": v["load"] * radius * bar / (2.0 * sqrt(3.0)) / 1.0e6,
        "wave_length": wave,
        "membrane_stiffness": membrane,
        "bending_stiffness": bending / 1.0e3,
        "equivalent_thickness": sqrt(32.0 / 3.0 * bending / membrane),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Overall buckling of a single-layer aluminium lattice dome, first estimate",
        version="1.0.0",
        summary=(
            "Buckling load of a shallow spherical dome of aluminium bars in triangles, taken as an even "
            "shell, for the first choice of bars."
        ),
        keywords=(
            "single layer lattice dome buckling load",
            "reticulated shell equivalent continuum aluminium",
            "geodesic dome aluminum overall stability",
            "铝合金 单层网壳 整体稳定",
            "铝合金 球面网壳 屈曲 等效连续壳",
        ),
        inputs=(
            load("load", "Even load on the surface, without load factors.", "kPa", "q_k"),
            positive("radius", "Radius of the sphere.", "mm", "R"),
            positive("bar_length", "Length of the bars between nodes.", "mm", "s"),
            positive("area", "Area of a bar.", "mm**2", "A"),
            positive("inertia", "Second moment of area of a bar for bending out of the surface.", "mm**4", "I"),
            positive(
                "knockdown",
                (
                    "Factor for bows of the surface, uneven load and flexible nodes. Published tests and studies of "
                    "domes give values far below 1; take it from the code or a study for your dome."
                ),
                "1",
                "α",
                hard_max=1.0,
            ),
            positive(
                "safety_factor",
                "Safety factor for the check with loads without load factors.",
                "1",
                "K",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=10.0,
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("allowable_load", "Load that is allowed.", "kPa", "q_a"),
            Output("critical_load", "Buckling load of the perfect shell.", "kPa", "q_cr"),
            Output("bar_force", "Compression in each bar under the load.", "kN", "N"),
            Output("wave_length", "Length of a full buckling wave.", "mm", "l_w"),
            Output("membrane_stiffness", "Stiffness of the even shell in its surface, E·t.", "N/mm", "B"),
            Output("bending_stiffness", "Bending stiffness of the even shell.", "N*m", "D"),
            Output("equivalent_thickness", "Thickness of a solid plate with the same ratio of both.", "mm", "t_e"),
        ),
        formulas=(
            "B = 2·E·A/(√3·s), D = 3·√3·E·I/(4·s)",
            "q_cr = 4·√(B·D)/R²",
            "q_a = α·q_cr/K, U = q_k/q_a",
            "N = q_k·R·s/(2·√3)",
            "l_w = 2·π·(D·R²/B)^(1/4) ≥ 4·s",
            "t_e = √(32·D/(3·B))",
        ),
        assumptions=(
            "The bars form triangles with equal sides, and the nodes are rigid.",
            "Twisting and sideways bending of the bars are not counted, which is on the safe side.",
            "The dome is a shallow cap with a stiff ring, under even load normal to its surface.",
        ),
        limitations=(
            ("This is a first estimate. A real design needs an analysis of all bars with bows and large deflections."),
            ("Uneven snow, long bars that buckle alone, and soft nodes often rule: check the bars with A-9305."),
        ),
        sources=(
            Source(
                title=("Buckling of a sphere of equivalent stiffness, for a triangular grid of bars (own derivation)"),
                license_status="own_derivation",
                note=(
                    "The classical buckling pressure of a thin sphere (Zoelly) written with membrane and bending "
                    "stiffness. Three sets of bars at 60 degrees give an isotropic layer with a Poisson ratio of "
                    "1/3."
                ),
            ),
        ),
        related=(
            "mechanical/A-9305",
            "mechanical/A-2101",
            "mechanical/A-1003",
        ),
        formula=_formula,
    )
)
