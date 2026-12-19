"""mechanical/G-4207 — GB 50017 effective web width of beam-columns with slender webs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4207"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.4.2, expressions (8.4.2-1) to (8.4.2-11); α_0 from (3.5.1)",
    note="Post-buckling design of I-section and box beam-columns whose web exceeds the grade S4 limit: "
    "effective width h_e = ρ·h_c of the compression zone, ρ = 1 for λ_n,p ≤ 0.75 and (1 − 0.19/λ_n,p)/λ_n,p "
    "above, λ_n,p = (h_w/t_w)/(28.1·√k_σ·ε_k), k_σ = 16/(2 − α_0 + √((2 − α_0)² + 0.112·α_0²)); split "
    "h_e1 = 2·h_e/(4 + α_0), h_e2 = h_e − h_e1 when the whole web is in compression (α_0 ≤ 1) and "
    "0.4·h_e, 0.6·h_e when part is in tension; k_σ = 4.0 for a box flange, the width shared equally by the "
    "two sides; and the strength, in-plane and out-of-plane checks on the effective section with the "
    "moment N·e. The compression-zone depth h_c = h_w/α_0 for α_0 > 1 is the linear stress diagram. "
    "Method cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 "
    "on 2026-12-19.",
)

CHECK_INPUTS = (
    "moment_x",
    "effective_area",
    "effective_modulus",
    "centroid_shift",
    "design_strength",
    "gamma_x",
    "stability_factor_x",
    "stability_factor_y",
    "beam_stability_factor",
    "beta_mx",
    "beta_tx",
    "euler_parameter_x",
)


def buckling_factor(alpha_0: float) -> float:
    """k_σ of (8.4.2-4)."""
    return 16.0 / (2.0 - alpha_0 + math.sqrt((2.0 - alpha_0) ** 2 + 0.112 * alpha_0**2))


def width_factor(ratio: float, k_sigma: float, eps: float) -> tuple[float, float]:
    """(λ_n,p, ρ) of (8.4.2-2) and (8.4.2-3)."""
    lam = ratio / (28.1 * math.sqrt(k_sigma) * eps)
    return lam, 1.0 if lam <= 0.75 else (1.0 - 0.19 / lam) / lam


def _formula(v, ctx):
    depth, thick = v["web_depth"], v["web_thickness"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    s_max, s_min = v["stress_max"], v["stress_min"]
    if s_min > s_max:
        raise CalcError(
            "invalid_value",
            "stress_min is larger than stress_max.",
            hint="Enter the larger compressive edge stress as stress_max.",
        )
    box_flange = v["plate"] == "box_flange"
    alpha_0 = (s_max - s_min) / s_max
    if alpha_0 > 2.0:
        raise CalcError(
            "out_of_scope",
            "α_0 is above 2: the tension at one edge is larger than the compression at the other.",
            hint="Enter the stresses of a member that is mainly in compression; α_0 runs from 0 to 2.",
        )
    k_sigma = 4.0 if box_flange else buckling_factor(alpha_0)
    lam, rho = width_factor(depth / thick, k_sigma, eps)
    compression = depth if alpha_0 <= 1.0 else depth / alpha_0
    effective = rho * compression
    if box_flange:
        first = second = 0.5 * effective
    elif alpha_0 <= 1.0:
        first = 2.0 * effective / (4.0 + alpha_0)
        second = effective - first
    else:
        first, second = 0.4 * effective, 0.6 * effective
    out = {
        "stress_gradient": alpha_0,
        "buckling_factor": k_sigma,
        "plate_slenderness": lam,
        "effective_width_factor": rho,
        "compression_depth": compression,
        "effective_width": effective,
        "effective_width_1": first,
        "effective_width_2": second,
        "steel_grade_factor": eps,
    }
    if rho == 1.0:
        ctx.warn("fully_effective", "λ_n,p ≤ 0.75: the whole compression zone is effective.")
    force = v["axial_force"]
    if force is not None:
        missing = [n for n in CHECK_INPUTS if v[n] is None]
        if missing:
            raise CalcError(
                "invalid_value",
                f"The member checks also need: {', '.join(missing)}.",
                hint="Enter them all, or leave axial_force out to get the effective width only.",
            )
        f, a_e, w_e = v["design_strength"], v["effective_area"], v["effective_modulus"]
        n, n_ex = force * 1e3, v["euler_parameter_x"] * 1e3
        m_total = v["moment_x"] * 1e6 + n * v["centroid_shift"]
        amp = 1.0 - 0.8 * n / n_ex
        if amp <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The axial force reaches 1.25 times N'_Ex.",
                hint="Reduce the slenderness or the axial force.",
            )
        eta = 0.7 if v["section"] == "closed" else 1.0
        out["strength_utilization"] = (n / a_e + m_total / (v["gamma_x"] * w_e)) / f
        out["in_plane_utilization"] = n / (v["stability_factor_x"] * a_e * f) + (
            v["beta_mx"] * v["moment_x"] * 1e6 + n * v["centroid_shift"]
        ) / (v["gamma_x"] * w_e * amp * f)
        out["out_of_plane_utilization"] = n / (v["stability_factor_y"] * a_e * f) + eta * (
            v["beta_tx"] * v["moment_x"] * 1e6 + n * v["centroid_shift"]
        ) / (v["beam_stability_factor"] * w_e * f)
        worst = max(out["strength_utilization"], out["in_plane_utilization"], out["out_of_plane_utilization"])
        if worst > 1.0:
            ctx.warn("check_exceeded", f"A member check on the effective section fails: utilization {worst:.2f}.")
    return out


def _opt(name, text, unit=None, symbol=None, **extra):
    if unit is not None:
        extra["unit"] = unit
    return Param(name, text, symbol=symbol, required=False, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Effective web width of beam-columns with slender webs (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective width of the web of an I-section or box beam-column whose web is more slender than "
            "grade S4, using post-buckling strength as in GB 50017 clause 8.4.2: buckling factor from the "
            "stress gradient, effective width factor ρ, and how the effective width is placed. With the "
            "effective section properties entered, the strength and stability checks of the clause are made."
        ),
        keywords=(
            "GB 50017 effective width beam-column web",
            "slender web post-buckling compression bending",
            "effective section beam-column",
            "S5 section web effective width",
            "压弯构件腹板有效宽度",
            "压弯构件屈曲后强度",
            "有效截面压弯构件",
            "腹板高厚比超限",
        ),
        inputs=(
            Param(
                "plate",
                "web (I-section or box web) or box_flange (k_σ = 4.0).",
                kind="choice",
                choices=("web", "box_flange"),
            ),
            Param("web_depth", "Depth of the web, or clear width of the box flange.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of that plate.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength of the steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param("stress_max", "Largest compressive stress at the web edge.", unit="MPa", symbol="σ_max", **_POS),
            Param(
                "stress_min",
                "Stress at the other edge of the web, compression positive, tension negative.",
                unit="MPa",
                symbol="σ_min",
            ),
            _opt("axial_force", "Design axial compression, to run the member checks.", "kN", "N", **_POS),
            _opt("moment_x", "Design moment about x.", "kN*m", "M_x", hard_min=0.0),
            _opt("effective_area", "Area of the effective section (no holes assumed).", "mm**2", "A_e", **_POS),
            _opt(
                "effective_modulus",
                "Modulus of the effective section for the more compressed fibre.",
                "mm**3",
                "W_e1x",
                **_POS,
            ),
            _opt(
                "centroid_shift",
                "Distance from the centroid of the effective section to that of the gross section.",
                "mm",
                "e",
                hard_min=0.0,
            ),
            _opt("design_strength", "Design strength f.", "MPa", "f", **_POS),
            _opt(
                "gamma_x",
                "Plasticity factor γ_x; 1.0 for sections beyond grade S3.",
                None,
                "γ_x",
                hard_min=1.0,
                hard_max=1.2,
            ),
            _opt(
                "stability_factor_x",
                "Column stability factor in the plane of bending.",
                None,
                "φ_x",
                hard_max=1.0,
                **_POS,
            ),
            _opt("stability_factor_y", "Column stability factor out of the plane.", None, "φ_y", hard_max=1.0, **_POS),
            _opt(
                "beam_stability_factor",
                "Beam stability factor φ_b; 1.0 for closed sections.",
                None,
                "φ_b",
                hard_max=1.0,
                **_POS,
            ),
            _opt("beta_mx", "In-plane equivalent moment factor.", None, "β_mx", **_POS),
            _opt("beta_tx", "Out-of-plane equivalent moment factor.", None, "β_tx", **_POS),
            _opt("euler_parameter_x", "N'_Ex = π²EA/(1.1λ_x²) (an output of G-4202 or G-4205).", "kN", "N'_Ex", **_POS),
            Param(
                "section",
                "open (I-section, η = 1.0) or closed (box, η = 0.7), for the out-of-plane check.",
                kind="choice",
                choices=("open", "closed"),
                default="open",
                default_reason="I-section unless stated.",
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width of the compression zone.", "mm", "h_e"),
            Output("effective_width_factor", "Effective width factor.", "1", "ρ"),
            Output(
                "effective_width_1", "Part at the more compressed edge (half the width for a box flange).", "mm", "h_e1"
            ),
            Output("effective_width_2", "Part at the other side of the compression zone.", "mm", "h_e2"),
            Output("strength_utilization", "(N/A_e + (M_x + N·e)/(γ_x·W_e1x))/f.", "1", "U_s"),
            Output("in_plane_utilization", "Left side of (8.4.2-10).", "1", "U_in"),
            Output("out_of_plane_utilization", "Left side of (8.4.2-11).", "1", "U_out"),
            Output("stress_gradient", "α_0 = (σ_max − σ_min)/σ_max.", "1", "α_0", intermediate=True),
            Output("buckling_factor", "Plate buckling factor.", "1", "k_σ", intermediate=True),
            Output("plate_slenderness", "Normalised plate slenderness.", "1", "λ_n,p", intermediate=True),
            Output("compression_depth", "Depth of the compression zone.", "mm", "h_c", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "α_0 = (σ_max − σ_min)/σ_max; h_c = h_w for α_0 ≤ 1, h_w/α_0 otherwise",
            "k_σ = 16/(2 − α_0 + √((2 − α_0)² + 0.112·α_0²)); 4.0 for a box flange",
            "λ_n,p = (h_w/t_w)/(28.1·√k_σ·ε_k)",
            "ρ = 1.0 for λ_n,p ≤ 0.75; otherwise ρ = (1 − 0.19/λ_n,p)/λ_n,p; h_e = ρ·h_c",
            "α_0 ≤ 1: h_e1 = 2·h_e/(4 + α_0), h_e2 = h_e − h_e1; α_0 > 1: h_e1 = 0.4·h_e, h_e2 = 0.6·h_e",
            "N/A_ne ± (M_x + N·e)/(γ_x·W_nex) ≤ f",
            "N/(φ_x·A_e·f) + (β_mx·M_x + N·e)/(γ_x·W_e1x·(1 − 0.8·N/N'_Ex)·f) ≤ 1.0",
            "N/(φ_y·A_e·f) + η·(β_tx·M_x + N·e)/(φ_b·W_e1x·f) ≤ 1.0",
        ),
        assumptions=(
            "Linear stress across the web; for α_0 > 1 the compression zone is h_w/α_0 deep.",
            "The strength check uses the gross effective properties (no bolt holes) and the compression side.",
            "The effective section properties A_e, W_e1x and e are worked out by the user from the effective "
            "widths; they are not computed here.",
        ),
        limitations=(
            "Flanges of I-sections must still meet the grade S4 limit; only box flanges may use an effective width.",
            "Plates may instead be stiffened by longitudinal stiffeners in pairs (clause 8.4.3).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4202", "mechanical/G-4203", "mechanical/G-1405", "mechanical/G-2306"),
        formula=_formula,
    )
)
