"""mechanical/G-3310 — longest unbraced length for a required moment, compact I shape, AISC 360 F2 inverted."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3001_aisc_flexure_compact_i import AISC_F2, OMEGA_B, PHI_B, limiting_lengths

CALC_ID = "mechanical/G-3310"

OWN = Source(
    title="Inversion of AISC 360 equations F2-2 to F2-4 for the unbraced length",
    license_status="own_derivation",
    note="F2-2 is linear in L_b and is solved directly; F2-3 with F2-4 becomes a quadratic in (L_b/r_ts)², "
    "q²·u² − 0.078·X·u − 1 = 0 with q = F_cr/(C_b·π²·E) and X = J/(S_x·h_o). L_m, the length up to which "
    "C_b lifts M_n to M_p, follows from F2-2 with M_n = M_p. Derived for this calculation and checked by "
    "putting the result back into G-3001.",
)


def max_unbraced_length(
    mn_req: float, fy: float, e: float, sx: float, zx: float, ry: float, rts: float, j: float, ho: float, cb: float
) -> tuple[float, float, float, float, int]:
    """Longest L_b with M_n ≥ mn_req (N·mm). Returns (L_b,max, L_p, L_r, L_m, zone)."""
    lp, lr = limiting_lengths(fy, e, ry, rts, j, sx, ho)
    mp = fy * zx
    mr = 0.7 * fy * sx
    lm = lp + (mp - mp / cb) * (lr - lp) / (mp - mr)
    if mn_req / cb >= mr:
        lb = lp + (mp - mn_req / cb) * (lr - lp) / (mp - mr)
        lb = max(lb, lp)
        return lb, lp, lr, lm, 0 if lb <= lp else 1
    q = mn_req / sx / (cb * math.pi**2 * e)
    a = 0.078 * j / (sx * ho)
    u = (a + math.sqrt(a**2 + 4.0 * q**2)) / (2.0 * q**2)
    return rts * math.sqrt(u), lp, lr, lm, 2


def _formula(v, ctx):
    fy, e, zx, sx = v["yield_strength"], v["elastic_modulus"], v["plastic_modulus"], v["elastic_section_modulus"]
    cb = v["cb"]
    mr = v["required_strength"] * 1.0e6
    mn_req = mr / PHI_B if v["design_basis"] == "LRFD" else mr * OMEGA_B
    mp = fy * zx
    if mn_req > mp * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"The required nominal moment {mn_req / 1e6:.1f} kN·m is above M_p = {mp / 1e6:.1f} kN·m; no "
            "unbraced length is short enough.",
            hint="Use a larger section.",
        )
    lb, lp, lr, lm, zone = max_unbraced_length(
        mn_req,
        fy,
        e,
        sx,
        zx,
        v["radius_of_gyration_y"],
        v["rts"],
        v["torsion_constant"],
        v["flange_centre_distance"],
        cb,
    )
    out = {
        "max_unbraced_length": lb,
        "limiting_length_lp": lp,
        "limiting_length_lr": lr,
        "full_plastic_length": lm,
        "required_nominal": mn_req / 1.0e6,
        "plastic_moment": mp / 1.0e6,
        "zone": float(zone),
    }
    if v["unbraced_length"] is not None:
        out["length_ratio"] = v["unbraced_length"] / lb
        if out["length_ratio"] > 1.0:
            ctx.warn(
                "bracing_too_far",
                f"The unbraced length is {out['length_ratio']:.2f} times the longest length for this moment.",
            )
    return out


def _positive(name: str, description: str, unit: str, symbol: str) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Longest unbraced length for a required moment (AISC 360 F2, inverted)",
        version="1.0.0",
        summary=(
            "For a doubly symmetric compact I-shaped beam bent about its major axis, finds the longest distance "
            "between lateral braces for which the AISC 360 section F2 flexural strength still carries a required "
            "moment, by solving the inelastic (F2-2) or elastic (F2-3, F2-4) lateral-torsional buckling equation "
            "for L_b. Also gives L_p, L_r and L_m, the length up to which C_b raises the strength to M_p. Use it "
            "to space braces; check the result with G-3001."
        ),
        keywords=(
            "AISC 360",
            "F2",
            "unbraced length",
            "brace spacing",
            "lateral bracing",
            "Lp Lr",
            "Lm",
            "lateral-torsional buckling",
            "W shape beam",
            "美标",
            "侧向支撑间距",
            "无支撑长度",
            "侧扭屈曲",
            "整体稳定",
            "支撑间距反算",
        ),
        inputs=(
            Param(
                "required_strength",
                "Required flexural strength: M_u for LRFD or M_a for ASD.",
                unit="kN*m",
                symbol="M_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b = 0.90 with factored moment. ASD: Ω_b = 1.67 with service moment. No default: it must "
                "match the moment.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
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
                "cb",
                "Lateral-torsional buckling modification factor for the segment (see G-3013).",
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
                "unbraced_length",
                "Proposed unbraced length, to compare with the result. Optional.",
                unit="mm",
                symbol="L_b",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("max_unbraced_length", "Longest unbraced length with enough strength.", "mm", "L_b,max"),
            Output("limiting_length_lp", "Limiting unbraced length for yielding.", "mm", "L_p"),
            Output(
                "limiting_length_lr", "Limiting unbraced length for inelastic lateral-torsional buckling.", "mm", "L_r"
            ),
            Output("full_plastic_length", "Length up to which C_b·(F2-2) reaches M_p.", "mm", "L_m"),
            Output("required_nominal", "Required nominal strength M_r/φ_b or Ω_b·M_r.", "kN*m", "M_n,req"),
            Output("plastic_moment", "Plastic moment F_y·Z_x.", "kN*m", "M_p"),
            Output("length_ratio", "Proposed L_b divided by L_b,max (when given).", "1"),
            Output(
                "zone",
                "0: L_b,max = L_p (needs full yielding with C_b = 1); 1: inelastic range; 2: elastic range.",
                "1",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "M_n,req = M_u/φ_b (φ_b = 0.90)  or  Ω_b·M_a (Ω_b = 1.67);   M_n,req ≤ M_p = F_y·Z_x",
            "L_p = 1.76·r_y·√(E/F_y);   L_r from (F2-6)",
            "M_n,req/C_b ≥ 0.7·F_y·S_x:",
            "   L_b,max = L_p + (M_p − M_n,req/C_b)·(L_r − L_p)/(M_p − 0.7·F_y·S_x) ≥ L_p",
            "otherwise: q = M_n,req/(S_x·C_b·π²·E),  X = J/(S_x·h_o)",
            "   u = (0.078·X + √((0.078·X)² + 4·q²))/(2·q²);   L_b,max = r_ts·√u",
            "L_m = L_p + (M_p − M_p/C_b)·(L_r − L_p)/(M_p − 0.7·F_y·S_x)",
        ),
        assumptions=(
            "Doubly symmetric I shape with compact flanges and web, bent about the major axis (c = 1).",
            "C_b is the same for any brace spacing tried; in practice C_b changes with the spacing.",
        ),
        limitations=(
            "Not for channels, noncompact or slender flanges or webs, singly symmetric shapes or minor-axis bending.",
            "Lateral-torsional buckling only; shear, web local effects and deflection are separate checks.",
        ),
        sources=(AISC_F2, OWN),
        related=("mechanical/G-3001", "mechanical/G-3013"),
        formula=_formula,
    )
)
