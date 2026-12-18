"""mechanical/G-2302 — overall stability of an axially compressed member, GB 50017 clause 7.2.1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2302"

# section class: (α1, then (α2, α3) for λ_n ≤ 1.05 and for λ_n > 1.05)
COEFFICIENTS = {
    "a": (0.41, (0.986, 0.152), (0.986, 0.152)),
    "b": (0.65, (0.965, 0.300), (0.965, 0.300)),
    "c": (0.73, (0.906, 0.595), (1.216, 0.302)),
    "d": (1.35, (0.868, 0.915), (1.375, 0.432)),
}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="7.2.1 and appendix D",
    note="Stability check N/(φ·A·f) ≤ 1 with the stability factor φ of section classes a, b, c and d from the "
    "closed-form expressions behind the appendix D tables. Method cited; text and tables not reproduced. "
    "Formula D.0.5-3 and the coefficients of table D.0.5 checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-18. The expression for λ_n ≤ 0.215 is not legible in that copy; 1 − α_1·λ_n² is used, "
    "which takes α_1 from the table and joins D.0.5-3 without a step at λ_n = 0.215.",
)


def stability_factor(normalised: float, section_class: str) -> float:
    a1, low, high = COEFFICIENTS[section_class]
    if normalised <= 0.215:
        return 1.0 - a1 * normalised**2
    a2, a3 = low if normalised <= 1.05 else high
    s = a2 + a3 * normalised + normalised**2
    return (s - math.sqrt(s**2 - 4.0 * normalised**2)) / (2.0 * normalised**2)


def _formula(v, ctx):
    fy, f = v["yield_strength"], v["design_strength"]
    slenderness = v["effective_length"] / v["radius_of_gyration"]
    normalised = slenderness / math.pi * math.sqrt(fy / v["elastic_modulus"])
    factor = stability_factor(normalised, v["section_class"])
    capacity = factor * v["area"] * f / 1000.0
    out = {
        "stability_factor": factor,
        "capacity": capacity,
        "slenderness": slenderness,
        "normalised_slenderness": normalised,
        "slenderness_over_epsilon": slenderness * math.sqrt(fy / 235.0),
    }
    if f > fy:
        ctx.warn(
            "design_strength_above_yield",
            f"The design strength f ({f:g} MPa) is above the yield strength ({fy:g} MPa). f is the yield "
            "strength divided by the resistance factor and should be the smaller of the two.",
        )
    if slenderness > 150.0:
        ctx.warn(
            "slenderness_above_150",
            f"λ = {slenderness:.0f}. GB 50017 limits the slenderness of main compression members to 150 "
            "(200 for bracing and other secondary members).",
        )
    if v["axial_force"] is not None:
        out["stress"] = v["axial_force"] * 1000.0 / (factor * v["area"])
        out["utilization"] = v["axial_force"] / capacity
        if out["utilization"] > 1.0:
            ctx.warn(
                "stability_not_satisfied",
                f"N/(φ·A·f) = {out['utilization']:.2f}, above 1.0.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial compression stability factor φ (GB 50017)",
        version="1.0.0",
        summary=(
            "Overall stability of a solid-web steel member in axial compression by GB 50017-2017 clause 7.2.1: "
            "the slenderness λ = l_0/i, the stability factor φ for section class a, b, c or d from the "
            "expressions of appendix D, the capacity φ·A·f and, with the axial force, the check N/(φ·A·f) ≤ 1. "
            "The slenderness is that for flexural buckling about the axis given; for torsional or "
            "flexural-torsional buckling enter the equivalent slenderness of clause 7.2.2 through the "
            "effective length."
        ),
        keywords=(
            "GB 50017",
            "axial compression stability",
            "stability factor phi",
            "column buckling",
            "slenderness ratio",
            "section class a b c d",
            "Q235",
            "Q355",
            "国标",
            "钢结构设计标准",
            "轴心受压",
            "整体稳定",
            "稳定系数",
            "轴压稳定",
            "长细比",
            "受压构件",
            "柱稳定",
        ),
        inputs=(
            Param(
                "design_strength",
                "Design value f of the steel strength in tension, compression and bending for the grade and "
                "thickness group, for example 215 MPa for Q235 up to 16 mm or 305 MPa for Q355 up to 16 mm "
                "(GB 50017 table 4.4.1). No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y of the steel, for example 235 MPa for Q235 or 355 MPa for Q355. It sets "
                "the normalised slenderness. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=500.0,
                range_reason="GB 50017 covers grades Q235 to Q460.",
            ),
            Param(
                "effective_length",
                "Effective length l_0 about the axis considered.",
                unit="mm",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration about the same axis.",
                unit="mm",
                symbol="i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "section_class",
                "Section class a, b, c or d from GB 50017 tables 7.2.1-1 and 7.2.1-2 for the section type, "
                "axis and plate thickness. No default: it depends on the section.",
                kind="choice",
                choices=tuple(COEFFICIENTS),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="value for steel in GB 50017 chapter 4",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Design axial compression N. Optional.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("stability_factor", "Stability factor of the axially compressed member.", "1", "φ"),
            Output("capacity", "Axial force at which N/(φ·A·f) = 1.", "kN", "N_max"),
            Output("slenderness", "Slenderness l_0/i.", "1", "λ"),
            Output("utilization", "N/(φ·A·f) (when the force is given); must not exceed 1.", "1"),
            Output("stress", "N/(φ·A) (when the force is given), to compare with f.", "MPa", "σ"),
            Output("normalised_slenderness", "λ_n = (λ/π)·√(f_y/E).", "1", "λ_n", intermediate=True),
            Output(
                "slenderness_over_epsilon",
                "λ/ε_k with ε_k = √(235/f_y), the argument of the appendix D tables.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "λ = l_0/i",
            "λ_n = (λ/π)·√(f_y/E)",
            "φ = 1 − α_1·λ_n²   for λ_n ≤ 0.215",
            "φ = ((α_2 + α_3·λ_n + λ_n²) − √((α_2 + α_3·λ_n + λ_n²)² − 4·λ_n²))/(2·λ_n²)   for λ_n > 0.215",
            "N_max = φ·A·f",
            "N/(φ·A·f) ≤ 1",
        ),
        assumptions=(
            "Solid-web member in uniform axial compression; plate width-to-thickness ratios meet clause 7.3.1, "
            "so the gross area is effective.",
            "The slenderness given is the governing one for the axis and buckling mode considered.",
        ),
        limitations=(
            "The section class and any equivalent slenderness for torsional or flexural-torsional buckling "
            "are inputs; they are not derived here.",
            "No strength check of the net section (clause 7.1) and no laced or battened members (clause 7.2.3).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2501", "mechanical/G-2101", "mechanical/G-2202", "mechanical/G-1201"),
        formula=_formula,
    )
)
