"""mechanical/G-2101 — compressive strength for flexural buckling, AISC 360 section E3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2101"
PHI_C, OMEGA_C = 0.90, 1.67

AISC_E3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, section E3 (flexural "
    "buckling of members without slender elements)",
    publisher="AISC",
    license_status="method_cited",
    note="Critical stress F_cr from the elastic buckling stress F_e, with the inelastic branch "
    "0.658^(F_y/F_e) and the elastic branch 0.877·F_e; φ_c = 0.90, Ω_c = 1.67. Method cited; text not "
    "reproduced. The 2022 edition writes the nominal stress as F_n; F_cr is kept here. Checked against "
    "the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def critical_stress(fy: float, e: float, slenderness: float) -> tuple[float, float, bool]:
    """Elastic buckling stress, critical stress, and whether the inelastic branch governs."""
    fe = math.pi**2 * e / slenderness**2
    inelastic = fy / fe <= 2.25
    return fe, (0.658 ** (fy / fe) * fy if inelastic else 0.877 * fe), inelastic


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    slenderness = v["effective_length"] / v["radius_of_gyration"]
    fe, fcr, inelastic = critical_stress(fy, e, slenderness)
    nominal = fcr * v["gross_area"] / 1000.0
    available = PHI_C * nominal if v["design_basis"] == "LRFD" else nominal / OMEGA_C
    out = {
        "slenderness": slenderness,
        "slenderness_limit": 4.71 * math.sqrt(e / fy),
        "elastic_buckling_stress": fe,
        "critical_stress": fcr,
        "nominal_strength": nominal,
        "available_strength": available,
        "inelastic_branch": 1.0 if inelastic else 0.0,
    }
    if slenderness > 200.0:
        ctx.warn(
            "slenderness_above_200",
            f"L_c/r = {slenderness:.0f}. The Specification's user note suggests keeping the slenderness of "
            "compression members at or below 200.",
        )
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required strength is {out['utilization']:.2f} times the available compressive strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column flexural buckling strength (AISC 360 E3)",
        version="1.1.0",
        summary=(
            "Compressive strength of a steel column for flexural buckling by AISC 360 section E3: the elastic "
            "buckling stress F_e from the slenderness L_c/r, the critical stress F_cr on the inelastic or the "
            "elastic branch of the column curve, the nominal strength F_cr·A_g and the available strength for "
            "LRFD (φ_c = 0.90) or ASD (Ω_c = 1.67). It applies to members without slender elements; check the "
            "governing axis by running it with the larger L_c/r. Torsional and flexural-torsional buckling are "
            "not covered."
        ),
        keywords=(
            "AISC 360",
            "E3",
            "column buckling",
            "flexural buckling",
            "compressive strength",
            "critical stress Fcr",
            "KL/r",
            "slenderness",
            "LRFD",
            "ASD",
            "美标",
            "轴心受压",
            "受压构件",
            "柱稳定",
            "弯曲屈曲",
            "长细比",
            "临界应力",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A992. No default: it "
                "depends on the steel.",
                unit="MPa",
                symbol="F_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by the Specification have yield stresses of about 36 to 100 ksi.",
            ),
            Param(
                "effective_length",
                "Effective length L_c = K·L about the axis considered.",
                unit="mm",
                symbol="L_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration about the same axis.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gross_area",
                "Gross area of the member.",
                unit="mm**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "LRFD: φ_c·P_n with φ_c = 0.90, to compare with factored loads. ASD: P_n/Ω_c with Ω_c = 1.67, to "
                "compare with service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "required_strength",
                "Required axial compressive strength on the same basis (P_u for LRFD, P_a for ASD). Optional.",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "φ_c·P_n (LRFD) or P_n/Ω_c (ASD).", "kN", "P_c"),
            Output("nominal_strength", "Nominal compressive strength F_cr·A_g.", "kN", "P_n"),
            Output("critical_stress", "Critical stress.", "MPa", "F_cr"),
            Output("elastic_buckling_stress", "Elastic buckling stress.", "MPa", "F_e"),
            Output("slenderness", "Slenderness L_c/r.", "1", "λ"),
            Output("utilization", "required_strength / available strength (when the load is given).", "1"),
            Output(
                "slenderness_limit",
                "4.71·√(E/F_y), the slenderness at which the curve changes branch.",
                "1",
                intermediate=True,
            ),
            Output(
                "inelastic_branch",
                "1 when the inelastic branch governs, 0 for the elastic branch.",
                "1",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "λ = L_c/r",
            "F_e = π²·E/λ²",
            "F_cr = 0.658^(F_y/F_e)·F_y   when λ ≤ 4.71·√(E/F_y) (F_y/F_e ≤ 2.25)",
            "F_cr = 0.877·F_e   otherwise",
            "P_n = F_cr·A_g",
            "LRFD: φ_c·P_n with φ_c = 0.90;   ASD: P_n/Ω_c with Ω_c = 1.67",
        ),
        assumptions=(
            "All elements of the cross section are nonslender, so the full gross area is effective.",
            "Flexural buckling about the axis whose L_c and r are given governs.",
        ),
        limitations=(
            "No torsional or flexural-torsional buckling (section E4), no single angles (E5), built-up members "
            "(E6) or slender elements (E7).",
            "One axis per run: the axis with the larger L_c/r governs.",
        ),
        sources=(AISC_E3,),
        related=("mechanical/G-2501", "mechanical/G-2202", "mechanical/G-2302", "mechanical/G-1201"),
        formula=_formula,
    )
)
