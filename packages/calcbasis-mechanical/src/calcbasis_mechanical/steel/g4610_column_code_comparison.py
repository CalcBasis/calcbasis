"""mechanical/G-4610 — flexural buckling resistance of one column by AISC 360, EN 1993-1-1 and GB 50017 side by side."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g1107_steel_constants import CONSTANTS
from .g2101_aisc_flexural_buckling import AISC_E3, OMEGA_C, PHI_C, critical_stress
from .g2202_en_flexural_buckling import EN_1993, IMPERFECTION, reduction_factor
from .g2302_gb_axial_stability import GB_50017, stability_factor

CALC_ID = "mechanical/G-4610"
E_AISC = CONSTANTS["AISC_360"][0]
E_EN = CONSTANTS["EN_1993_1_1"][0]
E_GB = CONSTANTS["GB_50017"][0]

COMPARISON = Source(
    title="Side-by-side use of AISC 360 section E3, EN 1993-1-1 clause 6.3.1 and GB 50017 clause 7.2.1",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Runs the three column checks already in the catalogue (G-2101, G-2202, G-2302) on the same member, each "
    "with the modulus of elasticity its own code states (29,000 ksi, 210,000 MPa, 206,000 MPa), and lines the "
    "results up. The comparison itself is not taken from any code.",
)


def _formula(v, ctx):
    area, fy, f = v["gross_area"], v["yield_strength"], v["design_strength"]
    lam = v["effective_length"] / v["radius_of_gyration"]
    fe, fcr, _ = critical_stress(fy, E_AISC, lam)
    nominal = fcr * area / 1000.0
    aisc = PHI_C * nominal if v["design_basis"] == "LRFD" else nominal / OMEGA_C
    lam_en = lam / math.pi * math.sqrt(fy / E_EN)
    _, chi = reduction_factor(lam_en, IMPERFECTION[v["en_curve"]])
    en = chi * area * fy / v["gamma_m1"] / 1000.0
    lam_gb = lam / math.pi * math.sqrt(fy / E_GB)
    phi = stability_factor(lam_gb, v["gb_class"])
    gb = phi * area * f / 1000.0
    out = {
        "slenderness": lam,
        "aisc_strength": aisc,
        "en_resistance": en,
        "gb_resistance": gb,
        "aisc_reduction": fcr / fy,
        "en_reduction": chi,
        "gb_reduction": phi,
        "en_to_aisc": en / aisc,
        "gb_to_aisc": gb / aisc,
        "aisc_elastic_stress": fe,
        "en_slenderness": lam_en,
        "gb_slenderness": lam_gb,
    }
    if v["axial_force"] is not None:
        n = v["axial_force"]
        out.update(aisc_utilization=n / aisc, en_utilization=n / en, gb_utilization=n / gb)
        worst = max(n / aisc, n / en, n / gb)
        if worst > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The axial force exceeds the resistance under at least one code (largest ratio {worst:.2f}).",
            )
    if lam > 200.0:
        ctx.warn(
            "slenderness_above_200",
            f"L/r = {lam:.0f}: above the AISC user-note value of 200; GB 50017 table 7.4.6 allows 150 for columns.",
        )
    elif lam > 150.0:
        ctx.warn(
            "gb_slenderness_limit", f"L/r = {lam:.0f}: above the GB 50017 limit of 150 for main compression members."
        )
    if v["design_basis"] == "ASD":
        ctx.warn(
            "asd_basis",
            "The AISC value is an ASD allowable strength, for service loads; the EN and GB values are design "
            "resistances for factored loads, so the ratios between them are not like for like.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial compression member resistance compared across AISC 360, EN 1993-1-1 and GB 50017",
        version="1.1.0",
        summary=(
            "Puts the flexural buckling resistance of one axially loaded steel column under three codes side by "
            "side: AISC 360 E3 (φ_c·F_cr·A_g, or F_cr·A_g/Ω_c), EN 1993-1-1 6.3.1 (χ·A·f_y/γ_M1 on the chosen "
            "buckling curve) and GB 50017 7.2.1 (φ·A·f on the chosen section class). The same area, effective "
            "length and radius of gyration go into all three, each code keeps its own modulus of elasticity, and the "
            "result gives each resistance, its reduction factor and its ratio to the AISC value."
        ),
        keywords=(
            "compression member",
            "code comparison",
            "AISC 360",
            "GB 50017",
            "柱稳定承载力",
            "轴压稳定",
            "三国规范对比",
            "规范对照",
        ),
        inputs=(
            Param(
                "gross_area",
                "Gross area of the section.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration about the buckling axis (run the weaker axis, or the larger L/r).",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length",
                "Effective (buckling) length about the same axis.",
                unit="mm",
                symbol="L_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength used by all three codes (F_y, f_y).",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels in the three codes have yield strengths of about 235 to 690 MPa.",
            ),
            Param(
                "design_strength",
                "GB 50017 design strength f of the steel for its thickness (table 4.4.1), for example 305 MPa for "
                "Q355 up to 16 mm. No default: it depends on the grade and thickness.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "en_curve",
                "EN 1993-1-1 buckling curve for the section and axis (table 6.2; G-2203 picks it).",
                kind="choice",
                choices=tuple(IMPERFECTION),
            ),
            Param(
                "gb_class",
                "GB 50017 section class for the axis (tables 7.2.1-1 and 7.2.1-2; G-2303 picks it).",
                kind="choice",
                choices=("a", "b", "c", "d"),
            ),
            Param(
                "gamma_m1",
                "EN partial factor γ_M1.",
                unit="1",
                symbol="γ_M1",
                default=1.0,
                default_reason="recommended value in EN 1993-1-1 6.1 note 2B; national annexes may differ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "AISC design basis: LRFD (φ_c = 0.90) or ASD (Ω_c = 1.67).",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="LRFD compares with the factored-load resistances of EN and GB",
            ),
            Param(
                "axial_force",
                "Design axial force, to get the utilization under each code.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("aisc_strength", "AISC available strength φ_c·P_n (or P_n/Ω_c).", "kN", "φ_cP_n"),
            Output("en_resistance", "EN buckling resistance N_b,Rd.", "kN", "N_b,Rd"),
            Output("gb_resistance", "GB stability resistance φ·A·f.", "kN", "φAf"),
            Output("en_to_aisc", "EN resistance over AISC strength.", "1"),
            Output("gb_to_aisc", "GB resistance over AISC strength.", "1"),
            Output("aisc_utilization", "N over the AISC strength.", "1"),
            Output("en_utilization", "N over the EN resistance.", "1"),
            Output("gb_utilization", "N over the GB resistance.", "1"),
            Output("slenderness", "L_c/r.", "1", "L_c/r"),
            Output("aisc_reduction", "F_cr/F_y.", "1", "F_cr/F_y", intermediate=True),
            Output("en_reduction", "χ.", "1", "χ", intermediate=True),
            Output("gb_reduction", "φ.", "1", "φ", intermediate=True),
            Output("aisc_elastic_stress", "F_e = π²E/(L_c/r)².", "MPa", "F_e", intermediate=True),
            Output("en_slenderness", "λ̄ with E = 210,000 MPa.", "1", "λ̄", intermediate=True),
            Output("gb_slenderness", "λ_n with E = 206,000 MPa.", "1", "λ_n", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "λ = L_c/r",
            "AISC:  F_e = π²E/λ²;   F_cr = 0.658^(F_y/F_e)·F_y or 0.877·F_e",
            "AISC:  φ_c·P_n = 0.90·F_cr·A",
            "EN:  λ̄ = (λ/π)·√(f_y/E);   χ from curve a0 to d",
            "EN:  N_b,Rd = χ·A·f_y/γ_M1",
            "GB:  λ_n = (λ/π)·√(f_y/E);   φ from class a to d",
            "GB:  N_u = φ·A·f",
        ),
        assumptions=(
            "Flexural buckling about one axis with the same effective length in all three codes; each code's own "
            "rules for effective length are not applied.",
            "E = 29,000 ksi (AISC), 210,000 MPa (EN) and 206,000 MPa (GB), as each code states.",
            "The section has no slender (AISC), class 4 (EN) or over-limit (GB) plates; check them with G-1410.",
        ),
        limitations=(
            "Torsional and flexural-torsional buckling, slender plates and combined axial force and bending are not "
            "covered.",
            "The codes ask for different load factors, so equal resistances do not mean equal safety.",
        ),
        sources=(AISC_E3, EN_1993, GB_50017, COMPARISON),
        related=(
            "mechanical/G-2101",
            "mechanical/G-2202",
            "mechanical/G-2302",
            "mechanical/G-2203",
            "mechanical/G-2303",
            "mechanical/G-1410",
        ),
        formula=_formula,
    )
)
