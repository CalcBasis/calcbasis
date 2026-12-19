"""mechanical/G-5106 — GB 50017 bending resistance with post-buckling strength and moment-shear interaction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5106"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.4.1 expressions (6.4.1-1) to (6.4.1-7), with (6.3.3-6) and (6.3.3-7)",
    note="Bending resistance M_eu = γ_x·α_e·W_x·f with the reduction α_e for the effective depth of the web, "
    "the effective depth factor ρ as a function of λ_n,b, the moment M_f carried by the flanges alone, and the "
    "interaction (V/(0.5·V_u) − 1)² + (M − M_f)/(M_eu − M_f) ≤ 1. Method cited; text not reproduced. Checked "
    "against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

RESTRAINT = {"restrained": 177.0, "unrestrained": 138.0}


def effective_depth_factor(slenderness: float) -> float:
    """ρ of (6.4.1-5) to (6.4.1-7)."""
    if slenderness <= 0.85:
        return 1.0
    if slenderness <= 1.25:
        return 1.0 - 0.82 * (slenderness - 0.85)
    return (1.0 - 0.2 / slenderness) / slenderness


def interaction_value(moment: float, shear: float, m_f: float, m_eu: float, v_u: float) -> float:
    """Left side of (6.4.1-1) with V not below 0.5·V_u and M not below M_f."""
    v = max(shear, 0.5 * v_u)
    m = max(moment, m_f)
    return (v / (0.5 * v_u) - 1.0) ** 2 + (m - m_f) / (m_eu - m_f)


def _formula(v, ctx):
    tw, hc, f = v["web_thickness"], v["compression_depth"], v["design_strength"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    lam = 2.0 * hc / tw / RESTRAINT[v["flange_restraint"]] / eps
    rho = effective_depth_factor(lam)
    alpha = 1.0 - (1.0 - rho) * hc**3 * tw / (2.0 * v["moment_of_inertia"])
    m_eu = v["plasticity_factor"] * alpha * v["section_modulus"] * f * 1e-6
    out = {
        "bending_resistance": m_eu,
        "modulus_reduction": alpha,
        "effective_depth_factor": rho,
        "bending_slenderness": lam,
        "steel_grade_factor": eps,
    }
    flange = [
        v[k] for k in ("larger_flange_area", "larger_flange_distance", "smaller_flange_area", "smaller_flange_distance")
    ]
    if any(x is not None for x in flange):
        if any(x is None for x in flange):
            raise CalcError(
                "invalid_value",
                "The flange moment needs the area and the centroid distance of both flanges.",
                hint="Enter larger_flange_area, larger_flange_distance, smaller_flange_area and "
                "smaller_flange_distance, or leave all four out.",
            )
        af1, hm1, af2, hm2 = flange
        out["flange_moment"] = (af1 * hm1**2 / hm2 + af2 * hm2) * f * 1e-6
    moment, shear, v_u = v["design_moment"], v["design_shear"], v["ultimate_shear"]
    if moment is not None:
        out["moment_utilization"] = moment / m_eu
    if shear is not None and v_u is not None:
        out["shear_utilization"] = shear / v_u
    if moment is not None and shear is not None:
        if v_u is None or "flange_moment" not in out:
            raise CalcError(
                "invalid_value",
                "The interaction check needs the shear resistance V_u and the flange data for M_f.",
                hint="Enter ultimate_shear (from G-5105) and the four flange inputs, or leave out design_shear "
                "to get the bending check alone.",
            )
        m_f = out["flange_moment"]
        if m_f >= m_eu:
            ctx.warn(
                "flanges_carry_moment",
                "M_f is not below M_eu, so the interaction expression does not apply; the moment and shear "
                "are checked separately.",
            )
            out["utilization"] = max(out["moment_utilization"], out["shear_utilization"])
        else:
            out["interaction"] = interaction_value(moment, shear, m_f, m_eu, v_u)
            out["utilization"] = max(out["interaction"], out["moment_utilization"], out["shear_utilization"])
        if out["utilization"] > 1.0:
            ctx.warn("resistance_exceeded", f"The check is not met: utilization {out['utilization']:.2f}.")
    elif moment is not None and out["moment_utilization"] > 1.0:
        ctx.warn("resistance_exceeded", f"M/M_eu = {out['moment_utilization']:.2f} exceeds 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending resistance with post-buckling web and moment-shear interaction (GB 50017)",
        version="1.0.0",
        summary=(
            "Bending resistance M_eu = γ_x·α_e·W_x·f of a welded I-beam whose web is allowed to buckle, "
            "GB 50017 clause 6.4.1, with the effective depth factor ρ from the normalized slenderness λ_n,b. "
            "With the flange data and the shear resistance V_u it also gives the moment M_f of the flanges "
            "alone and the interaction of moment and shear."
        ),
        keywords=(
            "GB 50017 post-buckling bending",
            "effective web depth factor rho",
            "moment shear interaction post-buckling",
            "Meu bending resistance slender web",
            "flange moment Mf",
            "屈曲后强度受弯承载力",
            "Meu 弯剪相关",
            "腹板有效高度系数",
            "弯剪共同作用屈曲后强度",
            "梁截面模量折减系数",
        ),
        inputs=(
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "compression_depth",
                "Depth of the web in bending compression with the whole section effective; h_0/2 for a doubly "
                "symmetric section.",
                unit="mm",
                symbol="h_c",
                **_POS,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area of the beam about the x axis with the whole section effective.",
                unit="mm**4",
                symbol="I_x",
                **_POS,
            ),
            Param(
                "section_modulus",
                "Gross section modulus of the beam for the extreme fibre in tension or compression, whichever "
                "is being checked.",
                unit="mm**3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "plasticity_factor",
                "Section plasticity factor γ_x: 1.05 for I-sections of grade S1 to S3, 1.0 for grade S4 or S5 "
                "or where fatigue is checked (see G-3201).",
                symbol="γ_x",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel, for example 215 MPa for Q235 and 305 MPa for Q355 up to 16 mm. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the web steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "flange_restraint",
                "Whether the compression flange is restrained against twisting (restrained, divisor 177) or "
                "not (unrestrained, divisor 138).",
                kind="choice",
                choices=tuple(RESTRAINT),
            ),
            Param(
                "larger_flange_area", "Area of the larger flange.", unit="mm**2", symbol="A_f1", required=False, **_POS
            ),
            Param(
                "larger_flange_distance",
                "Distance from the centroid of the larger flange to the neutral axis of the beam.",
                unit="mm",
                symbol="h_m1",
                required=False,
                **_POS,
            ),
            Param(
                "smaller_flange_area",
                "Area of the smaller flange.",
                unit="mm**2",
                symbol="A_f2",
                required=False,
                **_POS,
            ),
            Param(
                "smaller_flange_distance",
                "Distance from the centroid of the smaller flange to the neutral axis of the beam.",
                unit="mm",
                symbol="h_m2",
                required=False,
                **_POS,
            ),
            Param(
                "design_moment",
                "Design bending moment at the section.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "design_shear",
                "Design shear force at the same section.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ultimate_shear",
                "Shear resistance of the web with post-buckling strength, from G-5105.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("bending_resistance", "Bending resistance with the effective web.", "kN*m", "M_eu"),
            Output("flange_moment", "Moment the two flanges can carry alone.", "kN*m", "M_f"),
            Output(
                "interaction",
                "Left side of the moment-shear interaction.",
                "1",
                "(V/(0.5·V_u) − 1)² + (M − M_f)/(M_eu − M_f)",
            ),
            Output("utilization", "Largest of the interaction value, M/M_eu and V/V_u.", "1", "η"),
            Output("moment_utilization", "Design moment divided by M_eu.", "1", "M/M_eu"),
            Output("shear_utilization", "Design shear divided by V_u.", "1", "V/V_u"),
            Output(
                "modulus_reduction",
                "Reduction of the section modulus for the effective web.",
                "1",
                "α_e",
                intermediate=True,
            ),
            Output(
                "effective_depth_factor",
                "Effective depth factor of the compressed part of the web.",
                "1",
                "ρ",
                intermediate=True,
            ),
            Output(
                "bending_slenderness", "Normalized slenderness of the web in bending.", "1", "λ_n,b", intermediate=True
            ),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "M_eu = γ_x·α_e·W_x·f",
            "α_e = 1 − (1 − ρ)·h_c³·t_w/(2·I_x)",
            "λ_n,b ≤ 0.85: ρ = 1.0",
            "0.85 < λ_n,b ≤ 1.25: ρ = 1 − 0.82·(λ_n,b − 0.85)",
            "λ_n,b > 1.25: ρ = (1 − 0.2/λ_n,b)/λ_n,b",
            "λ_n,b = (2·h_c/t_w)/177/ε_k (flange restrained) or (2·h_c/t_w)/138/ε_k (not restrained)",
            "M_f = (A_f1·h_m1²/h_m2 + A_f2·h_m2)·f",
            "(V/(0.5·V_u) − 1)² + (M − M_f)/(M_eu − M_f) ≤ 1.0, with V ≥ 0.5·V_u and M ≥ M_f",
        ),
        assumptions=(
            "In the interaction V is taken as not less than 0.5·V_u and M as not less than M_f, as the clause "
            "says. So shear up to half of V_u leaves the full M_eu, and a moment up to M_f leaves the full V_u.",
            "M and V are the design values at the same cross-section.",
        ),
        limitations=(
            "The clause is for welded I-beams under static or indirect dynamic load; it is not used for crane girders.",
            "Section properties (I_x, W_x, h_c, flange areas and distances) are inputs.",
            "Overall (lateral-torsional) stability of the beam is a separate check.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5105", "mechanical/G-3201", "mechanical/G-5103"),
        formula=_formula,
    )
)
