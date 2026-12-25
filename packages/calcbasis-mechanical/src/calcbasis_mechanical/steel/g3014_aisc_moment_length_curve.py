"""mechanical/G-3014 — flexural strength of a compact I shape against its unbraced length, AISC 360 section F2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3001_aisc_flexure_compact_i import OMEGA_B, PHI_B, limiting_lengths

CALC_ID = "mechanical/G-3014"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
E = 199947.96  # 29,000 ksi

A360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    section="F1; F2 (F2-1 to F2-8c)",
    note="Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25. The inverse, the greatest unbraced length for a moment, is solved from F2-2 and F2-4 "
    "by CalcBasis. Method cited; text not reproduced.",
)


def nominal_moment(lb, cb, mp, mr, lp, lr, sx, rts, x):
    """M_n in N·mm; x = J/(S_x·h_o)."""
    if lb <= lp:
        return mp
    if lb <= lr:
        return min(mp, cb * (mp - (mp - mr) * (lb - lp) / (lr - lp)))
    s2 = (lb / rts) ** 2
    return min(mp, sx * cb * math.pi**2 * E / s2 * math.sqrt(1.0 + 0.078 * x * s2))


def greatest_length(mn, cb, mp, mr, lp, lr, sx, rts, x):
    """Largest L_b with a nominal strength of at least mn ≤ M_p."""
    if mn / cb >= mr:
        return lp + (mp - mn / cb) * (lr - lp) / (mp - mr)
    k = mn / (sx * cb * math.pi**2 * E)
    a = 0.078 * x
    # k = u·√(1 + a/u) with u = (r_ts/L_b)², so u² + a·u − k² = 0
    u = 2.0 * k * k / (a + math.sqrt(a * a + 4.0 * k * k))
    return max(lr, rts / math.sqrt(u))


def _formula(v, ctx):
    fy, zx, sx, rts = v["yield_strength"], v["plastic_modulus"], v["elastic_section_modulus"], v["rts"]
    j, ho, cb, longest = v["torsion_constant"], v["flange_centre_distance"], v["cb"], v["longest_length"]
    if zx <= 0.7 * sx:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is far below the elastic modulus, which no section has.",
            hint="Check that Z_x and S_x are not exchanged and that both have the right unit.",
        )
    factor = PHI_B if v["design_basis"] == "LRFD" else 1.0 / OMEGA_B
    lp, lr = limiting_lengths(fy, E, v["radius_of_gyration_y"], rts, j, sx, ho)
    mp, mr, x = fy * zx, 0.7 * fy * sx, j / (sx * ho)
    curve = (cb, mp, mr, lp, lr, sx, rts, x)

    def strength(lb):
        return factor * nominal_moment(lb, *curve) / 1e6

    out = {
        "plastic_strength": factor * mp / 1e6,
        "limiting_length_lp": lp,
        "limiting_length_lr": lr,
        "strength_at_lr": strength(lr),
        "slope": factor * (mp - mr) / (lr - lp) / 1e3,
        "plateau_length": greatest_length(mp, *curve),
    }
    for quarter in (1, 2, 3, 4):
        out[f"strength_{25 * quarter}"] = strength(longest * quarter / 4.0)
    if v["required_moment"] is not None:
        needed = v["required_moment"] * 1e6 / factor
        if needed > mp * (1.0 + 1e-12):
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {needed / mp:.2f} times the plastic strength. Closer braces do not help.",
            )
        else:
            out["greatest_length"] = greatest_length(needed, *curve)
            out["braces_needed"] = float(max(0, math.ceil(longest / out["greatest_length"] - 1e-9) - 1))
    return out


def _positive(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Beam strength against unbraced length, and greatest brace spacing (AISC 360 F2)",
        version="1.1.0",
        summary=(
            "The curve of available moment against unbraced length for a compact I shape by AISC 360 section F2: the two "
            "limits, the strength at four lengths, and the greatest distance between braces for a given moment."
        ),
        keywords=(
            "available moment vs unbraced length",
            "beam curve AISC 360",
            "maximum unbraced length for moment",
            "brace spacing steel beam",
            "lateral bracing spacing",
            "Lp Lr BF factor",
            "美标 受弯承载力 无支撑长度 曲线",
            "最大侧向支撑间距",
            "钢梁 侧向支撑 间距",
        ),
        inputs=(
            _positive("plastic_modulus", "Plastic modulus about the strong axis.", "mm^3", "Z_x"),
            _positive("elastic_section_modulus", "Elastic modulus about the strong axis.", "mm^3", "S_x"),
            _positive("radius_of_gyration_y", "Radius of gyration about the weak axis.", "mm", "r_y"),
            _positive("rts", "Effective radius of gyration; r_ts² = √(I_y·C_w)/S_x.", "mm", "r_ts"),
            _positive("torsion_constant", "Torsion constant.", "mm^4", "J"),
            _positive("flange_centre_distance", "Distance between the flange centroids.", "mm", "h_o"),
            _positive("yield_strength", "Specified minimum yield stress.", "MPa", "F_y"),
            Param(
                "design_basis",
                "LRFD: φ_b = 0.90. ASD: Ω_b = 1.67. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            _positive(
                "longest_length",
                "End of the curve, for example the span. Strengths are given at its quarters.",
                "mm",
                "L",
            ),
            Param(
                "cb",
                "Factor for the shape of the moment diagram (mechanical/G-3013), taken as the same at every length.",
                symbol="C_b",
                default=1.0,
                default_reason="Uniform moment, on the safe side.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param("required_moment", "Required moment M_u or M_a.", unit="kN*m", symbol="M_r", required=False, **_POS),
        ),
        outputs=(
            Output("plastic_strength", "Available strength of a well braced beam.", "kN*m", "M_px"),
            Output("limiting_length_lp", "Limit for the plastic moment with C_b = 1.", "mm", "L_p"),
            Output("limiting_length_lr", "Limit of inelastic buckling.", "mm", "L_r"),
            Output("strength_at_lr", "Available strength at L_r.", "kN*m", "M_rx"),
            Output("slope", "Loss of strength per length between L_p and L_r with C_b = 1.", "kN", "BF"),
            Output("plateau_length", "Greatest length with the full plastic strength for this C_b.", "mm", "L_pl"),
            Output("strength_25", "Available strength at a quarter of the longest length.", "kN*m", "M_1/4"),
            Output("strength_50", "Available strength at half of the longest length.", "kN*m", "M_1/2"),
            Output("strength_75", "Available strength at three quarters of the longest length.", "kN*m", "M_3/4"),
            Output("strength_100", "Available strength at the longest length.", "kN*m", "M_L"),
            Output("greatest_length", "Greatest distance between braces for the required moment.", "mm", "L_b,max"),
            Output(
                "braces_needed",
                "Braces between the ends of the longest length, at equal spacing.",
                "1",
                "n",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_n = F_y·Z_x for L_b ≤ L_p",
            "M_n = C_b·(M_p − (M_p − 0.7·F_y·S_x)·(L_b − L_p)/(L_r − L_p)) ≤ M_p for L_p < L_b ≤ L_r",
            "M_n = S_x·C_b·π²·E·(r_ts/L_b)²·√(1 + 0.078·J/(S_x·h_o)·(L_b/r_ts)²) ≤ M_p above L_r",
            "L_b,max from M_n(L_b,max) = M_r/0.90 (LRFD) or 1.67·M_r (ASD)",
            "BF = 0.90·(M_p − 0.7·F_y·S_x)/(L_r − L_p) (LRFD), with 1/1.67 for ASD",
        ),
        assumptions=(
            "Doubly symmetric I shape with compact flanges and web, bent about the strong axis.",
            "Braces hold the compression flange or stop the twist, and are strong enough themselves.",
        ),
        limitations=(
            "Flanges or webs that are not compact need mechanical/G-3002 to G-3004.",
            "The number of braces assumes that every segment has the full required moment and the same C_b.",
        ),
        sources=(A360,),
        related=("mechanical/G-3001", "mechanical/G-3013", "mechanical/G-3002"),
        formula=_formula,
    )
)
