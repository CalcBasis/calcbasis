"""mechanical/G-3001 — flexural strength of a compact doubly symmetric I shape about its major axis, AISC 360 F2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3001"
PHI_B, OMEGA_B = 0.90, 1.67

AISC_F2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F2 "
    "(doubly symmetric compact I-shaped members bent about their major axis)",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding (M_p = F_y·Z_x) and lateral-torsional buckling with the limiting lengths L_p and L_r; "
    "φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def limiting_lengths(fy: float, e: float, ry: float, rts: float, j: float, sx: float, ho: float) -> tuple[float, float]:
    """L_p and L_r for a doubly symmetric I shape (c = 1)."""
    x = j / (sx * ho)
    lp = 1.76 * ry * math.sqrt(e / fy)
    lr = 1.95 * rts * e / (0.7 * fy) * math.sqrt(x + math.sqrt(x**2 + 6.76 * (0.7 * fy / e) ** 2))
    return lp, lr


def _formula(v, ctx):
    fy, e, zx, sx = v["yield_strength"], v["elastic_modulus"], v["plastic_modulus"], v["elastic_section_modulus"]
    rts, j, ho, lb, cb = v["rts"], v["torsion_constant"], v["flange_centre_distance"], v["unbraced_length"], v["cb"]
    lp, lr = limiting_lengths(fy, e, v["radius_of_gyration_y"], rts, j, sx, ho)
    mp = fy * zx / 1.0e6
    out = {"plastic_moment": mp, "limiting_length_lp": lp, "limiting_length_lr": lr}
    if lb <= lp:
        mn, state = mp, 0.0
    elif lb <= lr:
        mn = min(mp, cb * (mp - (mp - 0.7 * fy * sx / 1.0e6) * (lb - lp) / (lr - lp)))
        state = 1.0
    else:
        slender = lb / rts
        fcr = cb * math.pi**2 * e / slender**2 * math.sqrt(1.0 + 0.078 * j / (sx * ho) * slender**2)
        out["critical_stress"] = fcr
        mn = min(mp, fcr * sx / 1.0e6)
        state = 2.0
    out["nominal_strength"] = mn
    out["available_strength"] = PHI_B * mn if v["design_basis"] == "LRFD" else mn / OMEGA_B
    out["limit_state"] = state
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {out['utilization']:.2f} times the available flexural strength.",
            )
    return out


def _positive(name: str, description: str, unit: str, symbol: str) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Flexural strength of compact I shapes, major axis (AISC 360 F2)",
        version="1.0.0",
        summary=(
            "Flexural strength of a doubly symmetric I-shaped beam with compact web and flanges, bent about "
            "its major axis, by AISC 360 section F2: the plastic moment M_p, the limiting unbraced lengths L_p "
            "and L_r, the nominal strength for yielding or for inelastic or elastic lateral-torsional buckling "
            "with the factor C_b, and the available strength for LRFD (φ_b = 0.90) or ASD (Ω_b = 1.67). Most "
            "rolled W shapes in 50 ksi steel are compact; check the flange and web first."
        ),
        keywords=(
            "AISC 360",
            "F2",
            "flexural strength",
            "beam bending",
            "lateral-torsional buckling",
            "Lp Lr",
            "plastic moment",
            "unbraced length",
            "W shape beam",
            "LRFD",
            "ASD",
            "美标",
            "受弯构件",
            "梁受弯承载力",
            "侧扭屈曲",
            "整体稳定",
            "塑性弯矩",
            "无支撑长度",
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
            _positive("plastic_modulus", "Plastic section modulus about the major axis.", "mm**3", "Z_x"),
            _positive("elastic_section_modulus", "Elastic section modulus about the major axis.", "mm**3", "S_x"),
            _positive("radius_of_gyration_y", "Radius of gyration about the minor axis.", "mm", "r_y"),
            _positive(
                "rts",
                "Effective radius of gyration r_ts from the shape tables; r_ts² = √(I_y·C_w)/S_x.",
                "mm",
                "r_ts",
            ),
            _positive("torsion_constant", "Torsional constant.", "mm**4", "J"),
            _positive("flange_centre_distance", "Distance between the flange centroids.", "mm", "h_o"),
            Param(
                "unbraced_length",
                "Length between points braced against lateral movement of the compression flange or twist. "
                "Use 0 for a beam with continuous lateral support.",
                unit="mm",
                symbol="L_b",
                hard_min=0.0,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n with φ_b = 0.90, to compare with factored loads. ASD: M_n/Ω_b with Ω_b = 1.67, to "
                "compare with service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "cb",
                "Lateral-torsional buckling modification factor (see G-3013).",
                symbol="C_b",
                default=1.0,
                default_reason="uniform moment over the unbraced length, which is the safe choice",
                hard_min=1.0,
                hard_max=5.0,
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
                "Required flexural strength on the same basis (M_u for LRFD, M_a for ASD). Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength.", "kN*m", "M_n"),
            Output("plastic_moment", "Plastic moment F_y·Z_x.", "kN*m", "M_p"),
            Output("limiting_length_lp", "Limiting unbraced length for yielding.", "mm", "L_p"),
            Output(
                "limiting_length_lr", "Limiting unbraced length for inelastic lateral-torsional buckling.", "mm", "L_r"
            ),
            Output("utilization", "required_strength / available strength (when the moment is given).", "1"),
            Output(
                "limit_state",
                "0: yielding (L_b ≤ L_p); 1: inelastic lateral-torsional buckling; 2: elastic lateral-torsional buckling.",
                "1",
                intermediate=True,
            ),
            Output(
                "critical_stress",
                "Elastic lateral-torsional buckling stress (when L_b > L_r).",
                "MPa",
                "F_cr",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "M_p = F_y·Z_x",
            "L_p = 1.76·r_y·√(E/F_y)",
            "L_r = 1.95·r_ts·(E/(0.7·F_y))·√(J/(S_x·h_o) + √((J/(S_x·h_o))² + 6.76·(0.7·F_y/E)²))",
            "L_b ≤ L_p:   M_n = M_p",
            "L_p < L_b ≤ L_r:   M_n = C_b·(M_p − (M_p − 0.7·F_y·S_x)·(L_b − L_p)/(L_r − L_p)) ≤ M_p",
            "L_b > L_r:   F_cr = C_b·π²·E/(L_b/r_ts)²·√(1 + 0.078·J/(S_x·h_o)·(L_b/r_ts)²);   M_n = F_cr·S_x ≤ M_p",
            "LRFD: φ_b·M_n with φ_b = 0.90;   ASD: M_n/Ω_b with Ω_b = 1.67",
        ),
        assumptions=(
            "Doubly symmetric I shape with compact flanges and web, bent about the major axis (c = 1).",
            "The ends of the unbraced length are restrained against lateral movement and twist.",
        ),
        limitations=(
            "Not for channels, noncompact or slender flanges or webs, singly symmetric shapes or minor-axis bending.",
            "Flexure only: shear, web local effects and deflection are separate checks.",
        ),
        sources=(AISC_F2,),
        related=("mechanical/G-3013", "mechanical/G-1201", "mechanical/G-2101"),
        formula=_formula,
    )
)
