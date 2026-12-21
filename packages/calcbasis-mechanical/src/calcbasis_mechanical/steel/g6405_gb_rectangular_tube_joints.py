"""mechanical/G-6405 — axial capacity of a branch at an unstiffened rectangular hollow section joint,
GB 50017-2017 clause 13.4.2 items 1 to 5 (T, Y and X joints, gapped and overlapped K and N joints, gapped KT joints) and
clause 13.4.3 (T joints with a branch moment) and clause 13.4.4 (joints reinforced with a face plate or side plates)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import COEFFICIENTS, stability_factor
from .g6204_gb_gusset_slenderness_limits import epsilon_k

CALC_ID = "mechanical/G-6405"
BETA_LOW = 0.85
MODES = (
    "chord_face",
    "chord_side_wall",
    "interpolated",
    "chord_shear",
    "effective_width",
    "punching_shear",
    "overlap",
)
THIN_WALL_LIMIT = 14.0

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="13.4.1 (table 13.4.1), 13.4.2 items 1 to 5, 13.4.3, 13.4.4, expressions (13.4.2-1) to "
    "(13.4.2-30), (13.4.3-1) to (13.4.3-9) and (13.4.4-1) to (13.4.4-5)",
    note="T, Y and X joints with β ≤ 0.85: N_ui = 1.8(h_i/(b·C·sinθ_i) + 2)·t²f/(C·sinθ_i)·ψ_n, C = (1 − β)^0.5, "
    "ψ_n = 1.0 − 0.25σ/(β·f) with the chord in compression (σ the larger chord compressive stress) and 1.0 in "
    "tension. β = 1.0: N_ui = (2h_i/sinθ_i + 10t)·t·f_k/sinθ_i·ψ_n; X joints with θ_i < 90° and h ≥ h_i/cosθ_i "
    "also N_ui = 2h·t·f_v/sinθ_i; f_k = f for a tension branch, 0.8φf (T, Y) or (0.65 sinθ_i)φf (X) for a "
    "compression branch, φ from λ = 1.73(h/t − 2)·(1/sinθ_i)^0.5. 0.85 < β < 1.0: linear in β between the two, "
    "and not above N_ui = 2.0(h_i − 2t_i + b_ei)t_i·f_i, b_ei = 10/(b/t)·t·f_y/(t_i·f_yi)·b_i ≤ b_i; for "
    "0.85 ≤ β ≤ 1 − 2t/b also not above 2.0(h_i/sinθ_i + b'_ei)·t·f_v/sinθ_i, b'_ei = 10/(b/t)·b_i ≤ b_i. "
    "Gapped K and N joints: the least of 8/sinθ_i·β·(b/(2t))^0.5·t²f·ψ_n, A_v·f_v/sinθ_i, 2.0(h_i − 2t_i + "
    "(b_i + b_ei)/2)t_i·f_i and, for β ≤ 1 − 2t/b, 2.0(h_i/sinθ_i + (b_i + b'_ei)/2)·t·f_v/sinθ_i; A_v = "
    "(2h + αb)t, α = (3t²/(3t² + 4a²))^0.5 (0 for circular branches); chord in the gap N = (A − α_v·A_v)f, "
    "α_v = 1 − (1 − (V/V_p)²)^0.5, V_p = A_v·f_v. Circular branches: D_i for b_i and h_i and the result times "
    "π/4. Overlapped K and N joints: 25% ≤ η_ov < 50%: N_ui = 2.0[(h_i − 2t_i)·η_ov/0.5 + (b_ei + b_ej)/2]t_i·f_i, "
    "b_ej = 10/(b_j/t_j)·t_j·f_yj/(t_i·f_yi)·b_i ≤ b_i; 50% ≤ η_ov < 80%: 2.0(h_i − 2t_i + (b_ei + b_ej)/2)t_i·f_i; "
    "80% ≤ η_ov < 100%: 2.0(h_i − 2t_i + (b_i + b_ej)/2)t_i·f_i; overlapped branch N_uj/(A_j·f_yj) ≤ "
    "N_ui/(A_i·f_yi). Gapped KT joints of rectangular branches (item 4): with no force in the vertical, a K joint "
    "without it; otherwise the K and N expressions with β = (b_1 + b_2 + b_3 + h_1 + h_2 + h_3)/(6b) and the gap "
    "between the two most loaded branches of opposite sign, and N_u1·sinθ_1 ≥ N_2·sinθ_2 + N_3·sinθ_3 (13.4.2-29), "
    "N_u1 ≥ N_1 (13.4.2-30); overlapped KT joints by the overlapped K and N expressions for each branch. "
    "T joints with a branch moment (13.4.3): β ≤ 0.85 and n ≤ 0.6: (N/N*_u1)² + (M/M_u1)² ≤ 1, "
    "otherwise N/N*_u1 + M/M_u1 ≤ 1; β ≤ 0.85: N*_u1 = t²f[(h_1/b)/(1 − β)·(2 − n²) + 4/√(1 − β)·(1 − n²)], "
    "M_u1 = t²h_1·f(b/(2h_1) + 2/√(1 − β) + (h_1/b)/(1 − β))(1 − n²), n = σ/f (0 in tension); β > 0.85: N*_u1 by "
    "13.4.2 and M_u1 the lesser of [W_1 − (1 − b_e/b)b_1t_1(h_1 − t_1)]f_1 with b_e = 10/(b/t)·t·f_y/(t_1·f_y1)·b_1 ≤ "
    "b_1, and 0.595t(h_1 + 5t)²(1 − 0.3n)f (t ≤ 2.75 mm) or 0.0025t(t² − 26.8t + 304.6)(h_1 + 5t)²(1 − 0.3n)f "
    "(2.75 mm < t ≤ 14 mm). Overlapped joints: b_i/b ≥ 0.25, b_i/t_i ≤ 33ε_k,i in compression, b/t and h/t ≤ 40, "
    "25% ≤ η_ov ≤ 100%, t_i/t_j ≤ 1.0, 0.75 ≤ b_i/b_j ≤ 1.0. Reinforced joints (13.4.4): with a face plate, "
    "tension branches of T, Y and X joints N_ui = 1.8(h_i/(b_p·C_p·sinθ_i) + 2)·t_p²·f_p/(C_p·sinθ_i), C_p = "
    "(1 − β_p)^0.5, β_p = b_i/b_p; compression branches with β_p ≤ 0.8: plate l_p ≥ 2b/sinθ_i and t_p ≥ 4t_1 − t; "
    "gapped K joints by 13.4.2 with t_p for t and f_p for f; with side plates the chord side wall expressions use "
    "t + t_p for t and A_v = 2h(t + t_p). "
    "β = b_1/b (T, Y, X), (b_1 + b_2 + h_1 + h_2)/(4b) (K, N), D_1/b or (D_1 + D_2)/b for circular "
    "branches. Range of table 13.4.1: b_i/b ≥ 0.25 (T, Y, X), ≥ 0.1 + 0.01b/t and β ≥ 0.35 (gapped K, N); "
    "b_i/t_i and h_i/t_i ≤ 37ε_k,i and ≤ 35 in compression, ≤ 35 in tension; 0.5 ≤ h_i/b_i ≤ 2.0; b/t and h/t "
    "≤ 35; 0.5(1 − β) ≤ a/b ≤ 1.5(1 − β) and a ≥ t_1 + t_2; circular branches 0.4 ≤ D_i/b ≤ 0.8, D_i/t_i ≤ "
    "44ε_k,i in compression and ≤ 50 in tension. Method cited; text not reproduced. Formula images checked "
    "against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def _warn_range(v, ctx, beta, joint):
    k_joint = joint in ("k_gap", "kt_gap")
    overlap = joint == "k_overlap"
    b, h, t = v["chord_width"], v["chord_height"], v["chord_thickness"]
    bi, ti = v["brace_width"], v["brace_thickness"]
    hi = bi if v["brace_shape"] == "circular" else v["brace_height"]
    eps = epsilon_k(v["brace_yield_strength"])
    compression = v["brace_force_sense"] == "compression"
    issues = []
    if v["brace_shape"] == "circular":
        if not 0.4 <= bi / b <= 0.8:
            issues.append(f"D_i/b = {bi / b:.2f} is outside 0.4 to 0.8")
        lim = 44.0 * eps if compression else 50.0
        if bi / ti > lim:
            issues.append(f"D_i/t_i = {bi / ti:.1f} exceeds {lim:.1f}")
    else:
        low = 0.1 + 0.01 * b / t if k_joint else 0.25
        if bi / b < low:
            issues.append(f"b_i/b = {bi / b:.3f} is below {low:.3f}")
        lim = (33.0 * eps if overlap else min(37.0 * eps, 35.0)) if compression else 35.0
        if max(bi, hi) / ti > lim:
            issues.append(f"b_i/t_i or h_i/t_i = {max(bi, hi) / ti:.1f} exceeds {lim:.1f}")
        if not 0.5 <= hi / bi <= 2.0:
            issues.append(f"h_i/b_i = {hi / bi:.2f} is outside 0.5 to 2.0")
    wall_limit = 40.0 if overlap else 35.0
    if max(b, h) / t > wall_limit:
        issues.append(f"b/t or h/t = {max(b, h) / t:.1f} exceeds {wall_limit:.0f}")
    if overlap:
        bj, tj = v["other_brace_width"], v["other_brace_thickness"]
        if ti / tj > 1.0:
            issues.append(f"t_i/t_j = {ti / tj:.2f} exceeds 1.0")
        if not 0.75 <= bi / bj <= 1.0:
            issues.append(f"b_i/b_j = {bi / bj:.2f} is outside 0.75 to 1.0")
    if k_joint:
        if beta < 0.35:
            issues.append(f"β = {beta:.3f} is below 0.35")
        a = v["gap"]
        if a < v["brace_thickness"] + v["other_brace_thickness"]:
            issues.append("the gap a is less than t_1 + t_2")
        if a / b < 0.5 * (1.0 - beta):
            issues.append(f"a/b = {a / b:.3f} is below 0.5(1 − β) = {0.5 * (1.0 - beta):.3f}")
    for msg in issues:
        ctx.warn("outside_table_13_4_1", f"{msg} (table 13.4.1).")


def _moment(v, ctx, out, beta, b_e):
    """T joint with a branch moment, 13.4.3."""
    if v["joint"] != "t_y" or v["brace_shape"] != "rectangular" or v["brace_angle"] != 90.0:
        raise CalcError(
            "out_of_scope",
            "The branch moment check of 13.4.3 covers T joints of rectangular tubes at 90°.",
            hint="Leave brace_moment empty, or use joint t_y with a rectangular branch at 90°.",
        )
    b, t, f = v["chord_width"], v["chord_thickness"], v["chord_design_strength"]
    b1, h1, t1, f1 = v["brace_width"], v["brace_height"], v["brace_thickness"], v["brace_design_strength"]
    n = v["chord_compressive_stress"] / f
    out["chord_stress_ratio"] = n
    if beta <= BETA_LOW:
        r = math.sqrt(1.0 - beta)
        n_star = t**2 * f * ((h1 / b) / (1.0 - beta) * (2.0 - n**2) + 4.0 / r * (1.0 - n**2))
        m_u = t**2 * h1 * f * (b / (2.0 * h1) + 2.0 / r + (h1 / b) / (1.0 - beta)) * (1.0 - n**2)
    else:
        if v["brace_modulus"] is None:
            raise CalcError(
                "missing_input",
                "With β above 0.85 the moment capacity (13.4.3-6) needs the branch section modulus W_1.",
                hint="Enter brace_modulus.",
            )
        if t > THIN_WALL_LIMIT:
            raise CalcError(
                "out_of_scope",
                f"t = {t:.1f} mm: (13.4.3-8) and (13.4.3-9) cover chord walls up to 14 mm.",
                hint="Use a chord wall of 14 mm or less.",
            )
        n_star = out["capacity"] * 1e3
        m_flange = (v["brace_modulus"] - (1.0 - b_e / b) * b1 * t1 * (h1 - t1)) * f1
        if t <= 2.75:
            m_wall = 0.595 * t * (h1 + 5.0 * t) ** 2 * (1.0 - 0.3 * n) * f
        else:
            m_wall = 0.0025 * t * (t**2 - 26.8 * t + 304.6) * (h1 + 5.0 * t) ** 2 * (1.0 - 0.3 * n) * f
        m_u = min(m_flange, m_wall)
    out["axial_capacity_with_moment"] = n_star / 1e3
    out["moment_capacity"] = m_u / 1e6
    axial = (v["brace_force"] or 0.0) * 1e3 / n_star
    bending = v["brace_moment"] * 1e6 / m_u
    quadratic = beta <= BETA_LOW and n <= 0.6
    out["moment_interaction"] = axial**2 + bending**2 if quadratic else axial + bending
    if out["moment_interaction"] > 1.0:
        ctx.warn(
            "moment_interaction_fails",
            f"The axial and moment interaction of 13.4.3 is {out['moment_interaction']:.2f}, above 1.",
        )


def _face_plate(v, ctx, out, hi, s, unreinforced):
    """T, Y or X joint with a plate on the chord face, 13.4.4 item 1."""
    bi, b, t = v["brace_width"], v["chord_width"], v["chord_thickness"]
    tp, fp, bp = v["plate_thickness"], v["plate_strength"], v["plate_width"]
    if bp is None:
        raise CalcError("missing_input", "A face plate needs its width b_p.", hint="Enter plate_width.")
    if bp <= bi:
        raise CalcError("invalid_value", "The face plate should be wider than the branch.", hint="Check plate_width.")
    beta_p = bi / bp
    out["plate_width_ratio"] = beta_p
    if v["brace_force_sense"] == "tension":
        cp = math.sqrt(1.0 - beta_p)
        return 1.8 * (hi / (bp * cp * s) + 2.0) * tp**2 * fp / (cp * s)
    if beta_p > 0.8:
        raise CalcError(
            "out_of_scope",
            f"β_p = {beta_p:.3f} exceeds 0.8, the limit of (13.4.4-4) and (13.4.4-5) for compression branches.",
            hint="Use a wider face plate.",
        )
    need_l = 2.0 * b / s
    need_t = 4.0 * v["brace_thickness"] - t
    out["required_plate_length"] = need_l
    out["required_plate_thickness"] = need_t
    if tp < need_t:
        ctx.warn("plate_too_thin", f"t_p = {tp:.1f} mm is less than 4t_1 − t = {need_t:.1f} mm (13.4.4-5).")
    if v["plate_length"] is None:
        ctx.warn("plate_length", f"The face plate should be at least 2b/sinθ_i = {need_l:.0f} mm long (13.4.4-4).")
    elif v["plate_length"] < need_l:
        ctx.warn("plate_too_short", f"l_p = {v['plate_length']:.0f} mm is less than 2b/sinθ_i = {need_l:.0f} mm.")
    ctx.warn(
        "plate_not_credited",
        "For a compression branch 13.4.4 sizes the face plate but gives no capacity; the capacity shown is that of "
        "the unreinforced chord face.",
    )
    return unreinforced


def _kt_checks(v, out, s1):
    """(13.4.2-29) and (13.4.2-30) of a gapped KT joint, with force magnitudes."""
    if v["brace_force"] is None or v["other_brace_force"] is None:
        raise CalcError(
            "missing_input",
            "A KT joint check needs the forces N_1 and N_2 of the diagonals and N_3 of the vertical.",
            hint="Enter brace_force, other_brace_force and vertical_brace_force.",
        )
    th2 = v["other_brace_angle"] if v["other_brace_angle"] is not None else v["brace_angle"]
    s2 = math.sin(math.radians(th2))
    s3 = math.sin(math.radians(v["vertical_brace_angle"]))
    n1, n2, n3 = v["brace_force"], v["other_brace_force"], v["vertical_brace_force"]
    cap = out["capacity"]
    out["kt_component_ratio"] = (n2 * s2 + n3 * s3) / (cap * s1)
    out["utilization"] = max(n1 / cap, out["kt_component_ratio"])


def _formula(v, ctx):
    b, h, t = v["chord_width"], v["chord_height"], v["chord_thickness"]
    f, fv, fy = v["chord_design_strength"], v["chord_shear_strength"], v["chord_yield_strength"]
    fi, fyi, ti = v["brace_design_strength"], v["brace_yield_strength"], v["brace_thickness"]
    circular = v["brace_shape"] == "circular"
    bi = v["brace_width"]
    hi = bi if circular else v["brace_height"]
    if not circular and hi is None:
        raise CalcError("missing_input", "A rectangular branch needs its height h_i.", hint="Enter brace_height.")
    theta = math.radians(v["brace_angle"])
    s = math.sin(theta)
    joint = v["joint"]
    kt = joint == "kt_gap"
    if kt:
        if circular:
            raise CalcError(
                "out_of_scope",
                "13.4.2 item 4 covers KT joints with rectangular branches; item 5 does not extend it to circular ones.",
                hint="Use rectangular branches, or check a circular-branch joint as a K joint.",
            )
        if v["vertical_brace_force"] is None or v["vertical_brace_force"] == 0.0:
            ctx.warn(
                "vertical_unloaded",
                "With no force in the vertical the joint is checked as a gapped K joint without it (13.4.2 item 4); "
                "the gap is the toe distance of the two diagonals.",
            )
            kt = False
            joint = "k_gap"
    k_joint = joint in ("k_gap", "kt_gap")
    overlap = joint == "k_overlap"
    if bi > b:
        raise CalcError(
            "invalid_value",
            "The branch is wider than the chord.",
            hint="Check brace_width and chord_width: the branch sits on the chord face.",
        )
    out = {}
    if k_joint:
        if v["gap"] is None or v["other_brace_thickness"] is None:
            raise CalcError(
                "missing_input",
                "A gapped K or N joint needs the gap a and the wall thickness of the other branch.",
                hint="Enter gap and other_brace_thickness.",
            )
        b2 = v["other_brace_width"] if v["other_brace_width"] is not None else bi
        h2 = v["other_brace_height"] if v["other_brace_height"] is not None else hi
        if circular:
            beta = (bi + b2) / b
        elif kt:
            b3 = v["vertical_brace_width"] if v["vertical_brace_width"] is not None else bi
            h3 = v["vertical_brace_height"] if v["vertical_brace_height"] is not None else b3
            if b3 > b:
                raise CalcError(
                    "invalid_value",
                    "The vertical is wider than the chord.",
                    hint="Check vertical_brace_width and chord_width.",
                )
            beta = (bi + b2 + b3 + hi + h2 + h3) / (6.0 * b)
        else:
            beta = (bi + hi + b2 + h2) / (4.0 * b)
        a = v["gap"]
        if a / b > 1.5 * (1.0 - beta):
            raise CalcError(
                "out_of_scope",
                f"a/b = {a / b:.3f} exceeds 1.5(1 − β) = {1.5 * (1.0 - beta):.3f}: table 13.4.1 note 1 checks each "
                "branch as a T or Y joint.",
                hint="Use joint t_y for each branch.",
            )
    elif overlap:
        eta = v["overlap_ratio"]
        if eta is None or v["other_brace_width"] is None or v["other_brace_thickness"] is None:
            raise CalcError(
                "missing_input",
                "An overlapped K or N joint needs the overlap ratio and the width and wall thickness of the "
                "overlapped branch.",
                hint="Enter overlap_ratio, other_brace_width and other_brace_thickness.",
            )
        if not 25.0 <= eta <= 100.0:
            raise CalcError(
                "out_of_scope",
                f"η_ov = {eta:.0f}% is outside 25% to 100% (table 13.4.1).",
                hint="Overlaps below 25% are not covered by 13.4.2 item 3.",
            )
        bj = v["other_brace_width"]
        if circular:
            beta = (bi + bj) / b
        else:
            h2 = v["other_brace_height"] if v["other_brace_height"] is not None else hi
            beta = (bi + hi + bj + h2) / (4.0 * b)
    else:
        beta = bi / b
    out["width_ratio"] = beta
    _warn_range(v, ctx, beta, "k_gap" if kt else joint)
    sigma = v["chord_compressive_stress"]
    psi = 1.0 - 0.25 * sigma / (beta * f)
    if psi <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"ψ_n = {psi:.3f}: the chord compressive stress leaves no capacity by (13.4.2-3).",
            hint="Check the chord compressive stress σ.",
        )
    out["chord_stress_factor"] = psi
    reinf = v["reinforcement"]
    tf, ff, tw = t, f, t
    if reinf != "none":
        tp = v["plate_thickness"]
        if tp is None:
            raise CalcError("missing_input", "A reinforced joint needs the plate thickness t_p.",
                            hint="Enter plate_thickness.")  # fmt: skip
        if overlap or circular or v["joint"] == "kt_gap":
            raise CalcError(
                "out_of_scope",
                "13.4.4 covers T, Y, X and gapped K joints of rectangular branches.",
                hint="Set reinforcement to none for overlapped joints or circular branches.",
            )
        if reinf == "side_plates":
            tw = t + tp
        else:
            if v["plate_strength"] is None:
                raise CalcError("missing_input", "A face plate needs its design strength f_p.",
                                hint="Enter plate_strength.")  # fmt: skip
            if k_joint:
                tf, ff = tp, v["plate_strength"]
            elif beta > BETA_LOW:
                raise CalcError(
                    "out_of_scope",
                    f"β = {beta:.3f}: a face plate strengthens the chord face mode of joints with β ≤ 0.85.",
                    hint="Use side plates for joints governed by the chord side wall.",
                )
    b_e = min(bi, 10.0 / (b / tf) * tf * fy / (ti * fyi) * bi)
    b_ep = min(bi, 10.0 / (b / tf) * bi)
    punch_applies = beta <= 1.0 - 2.0 * tf / b
    candidates = {}
    if overlap:
        bj, tj = v["other_brace_width"], v["other_brace_thickness"]
        fyj = v["other_brace_yield_strength"] if v["other_brace_yield_strength"] is not None else fyi
        b_ej = min(bi, 10.0 / (bj / tj) * tj * fyj / (ti * fyi) * bi)
        out["overlap_effective_width"] = b_ej
        if eta < 50.0:
            n_ov = 2.0 * ((hi - 2.0 * ti) * eta / 100.0 / 0.5 + (b_e + b_ej) / 2.0) * ti * fi
        elif eta < 80.0:
            n_ov = 2.0 * (hi - 2.0 * ti + (b_e + b_ej) / 2.0) * ti * fi
        else:
            n_ov = 2.0 * (hi - 2.0 * ti + (bi + b_ej) / 2.0) * ti * fi
        candidates["overlap"] = n_ov
    elif k_joint:
        alpha = 0.0 if circular else math.sqrt(3.0 * t**2 / (3.0 * t**2 + 4.0 * v["gap"] ** 2))
        av = 2.0 * h * tw if reinf == "side_plates" else (2.0 * h + alpha * b) * t
        out["shear_area"] = av
        candidates["chord_face"] = 8.0 / s * beta * math.sqrt(b / (2.0 * tf)) * tf**2 * ff * psi
        candidates["chord_shear"] = av * fv / s
        candidates["effective_width"] = 2.0 * (hi - 2.0 * ti + (bi + b_e) / 2.0) * ti * fi
        if punch_applies:
            candidates["punching_shear"] = 2.0 * (hi / s + (bi + b_ep) / 2.0) * tf * fv / s
        if v["gap_shear"] is not None:
            vp = av * fv
            ratio = v["gap_shear"] * 1e3 / vp
            if ratio > 1.0:
                ctx.warn("gap_shear_exceeds", f"V/V_p = {ratio:.2f}: the chord shear in the gap exceeds A_v·f_v.")
            else:
                alpha_v = 1.0 - math.sqrt(1.0 - ratio**2)
                out["gap_shear_factor"] = alpha_v
                if v["chord_area"] is not None:
                    out["chord_gap_capacity"] = (v["chord_area"] - alpha_v * av) * f / 1e3
    else:

        def face(bt: float) -> float:
            c = math.sqrt(1.0 - bt)
            p = 1.0 - 0.25 * sigma / (bt * f)
            return 1.8 * (hi / (b * c * s) + 2.0) * t**2 * f / (c * s) * p

        def wall() -> float:
            if v["brace_force_sense"] == "tension":
                fk = f
            else:
                if v["section_class"] is None:
                    raise CalcError(
                        "missing_input",
                        "A compression branch with β above 0.85 needs the section class for φ of (13.4.2-8, -9).",
                        hint="Enter section_class (a, b, c or d) for the chord side wall.",
                    )
                lam = 1.73 * (h / tw - 2.0) * math.sqrt(1.0 / s)
                phi = stability_factor(lam / math.pi * math.sqrt(fy / v["elastic_modulus"]), v["section_class"])
                out["side_wall_slenderness"] = lam
                out["stability_factor"] = phi
                fk = 0.8 * phi * f if joint == "t_y" else 0.65 * s * phi * f
            out["side_wall_strength"] = fk
            n = (2.0 * hi / s + 10.0 * tw) * tw * fk / s * psi
            if joint == "x" and v["brace_angle"] < 90.0 and h >= hi / math.cos(theta):
                n = min(n, 2.0 * h * tw * fv / s)
            return n

        if reinf == "face_plate":
            candidates["chord_face"] = _face_plate(v, ctx, out, hi, s, face(beta))
        elif beta <= BETA_LOW:
            candidates["chord_face"] = face(beta)
            if reinf == "side_plates":
                ctx.warn(
                    "side_plates_unused",
                    f"β = {beta:.3f} ≤ 0.85: the chord face governs and side plates do not change the capacity.",
                )
        else:
            n_low, n_high = face(BETA_LOW), wall()
            if beta >= 1.0:
                candidates["chord_side_wall"] = n_high
            else:
                candidates["interpolated"] = n_low + (n_high - n_low) * (beta - BETA_LOW) / (1.0 - BETA_LOW)
        if beta >= BETA_LOW:
            candidates["effective_width"] = 2.0 * (hi - 2.0 * ti + b_e) * ti * fi
            if punch_applies:
                candidates["punching_shear"] = 2.0 * (hi / s + b_ep) * tf * fv / s
    factor = math.pi / 4.0 if circular else 1.0
    caps = {k: val * factor / 1e3 for k, val in candidates.items()}
    mode = min(caps, key=caps.get)
    out["capacity"] = caps[mode]
    out["governing_mode"] = MODES.index(mode) + 1
    for k, val in caps.items():
        out[f"{k}_capacity"] = val
    out["effective_width"] = b_e
    if overlap and v["brace_area"] is not None and v["other_brace_area"] is not None:
        out["overlapped_capacity"] = out["capacity"] * v["other_brace_area"] * fyj / (v["brace_area"] * fyi)
    if v["brace_moment"] is not None:
        _moment(v, ctx, out, beta, b_e)
    if kt:
        _kt_checks(v, out, s)
    elif v["brace_force"] is not None:
        out["utilization"] = v["brace_force"] / out["capacity"]
    if "utilization" in out:
        if out["utilization"] > 1.0:
            ctx.warn("joint_fails", f"The branch force is at {out['utilization']:.2f} of the joint capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular hollow section joints: branch axial capacity, T, Y, X and gapped K joints (GB 50017)",
        version="1.3.0",
        summary=(
            "Axial capacity of a rectangular or circular branch welded without stiffeners to a rectangular hollow "
            "section chord by GB 50017-2017 13.4.2: chord face plastification for β ≤ 0.85, chord side wall "
            "buckling or shear for β = 1.0 with linear interpolation between, the effective width and punching "
            "shear limits, and for gapped K and N joints the chord face, chord shear in the gap, effective width "
            "and punching shear, with the axial capacity of the chord in the gap; gapped KT joints by (13.4.2-29) and "
            "(13.4.2-30); overlapped K and N joints by the overlap ratio; the axial and moment interaction of T joints (13.4.3); and joints reinforced with a face "
            "plate or side plates (13.4.4). The range of table 13.4.1 is "
            "checked."
        ),
        keywords=(
            "rectangular hollow section joint capacity",
            "RHS truss joint chord face plastification",
            "square tube K joint gap",
            "矩形管节点承载力",
            "方钢管 直接焊接节点 支管承载力",
            "矩形钢管 K形间隙节点",
            "方管 KT形节点",
            "方管桁架节点 主管表面塑性",
        ),
        inputs=(
            Param(
                "joint",
                "Joint type: T or Y (t_y), X (x), gapped K or N (k_gap), overlapped K or N (k_overlap) or gapped KT "
                "(kt_gap: branch 1 is brace_*, branch 2 other_brace_*, the vertical vertical_brace_*).",
                kind="choice",
                choices=("t_y", "x", "k_gap", "k_overlap", "kt_gap"),
            ),
            Param("chord_width", "Chord width b (the face the branch is welded to).", unit="mm", symbol="b", **_POS),
            Param("chord_height", "Chord height h (in the plane of the joint).", unit="mm", symbol="h", **_POS),
            Param("chord_thickness", "Chord wall thickness.", unit="mm", symbol="t", **_POS),
            Param("chord_design_strength", "Design strength f of the chord.", unit="MPa", symbol="f", **_POS),
            Param("chord_shear_strength", "Shear design strength f_v of the chord.", unit="MPa", symbol="f_v", **_POS),
            Param("chord_yield_strength", "Yield strength f_y of the chord.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "brace_shape",
                "Branch section: rectangular or circular (D_i for b_i and h_i, result times π/4).",
                kind="choice",
                choices=("rectangular", "circular"),
                default="rectangular",
                default_reason="the main case of 13.4.2",
            ),
            Param(
                "brace_width",
                "Branch width b_i across the chord face, or outside diameter D_i of a circular branch.",
                unit="mm",
                symbol="b_i",
                **_POS,
            ),
            Param(
                "brace_height",
                "Branch height h_i along the chord (rectangular branches).",
                unit="mm",
                symbol="h_i",
                required=False,
                **_POS,
            ),
            Param("brace_thickness", "Branch wall thickness.", unit="mm", symbol="t_i", **_POS),
            Param("brace_design_strength", "Design strength f_i of the branch.", unit="MPa", symbol="f_i", **_POS),
            Param("brace_yield_strength", "Yield strength f_yi of the branch.", unit="MPa", symbol="f_yi", **_POS),
            Param(
                "brace_angle",
                "Angle θ_i between branch and chord axes.",
                unit="deg",
                symbol="θ_i",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "brace_force_sense",
                "Branch in tension or compression (sets f_k and the limits of table 13.4.1).",
                kind="choice",
                choices=("compression", "tension"),
            ),
            Param(
                "chord_compressive_stress",
                "Larger absolute axial compressive stress in the chord on either side of the joint; 0 when the chord "
                "is in tension.",
                unit="MPa",
                symbol="σ",
                default=0.0,
                default_reason="ψ_n = 1.0, as for a chord in tension",
                hard_min=0.0,
            ),
            Param(
                "section_class",
                "Section class for φ of the chord side wall (β above 0.85, compression branch); the clause does not "
                "name one.",
                kind="choice",
                choices=tuple(COEFFICIENTS),
                required=False,
            ),
            Param(
                "gap",
                "Gap a between the two branches on the chord face (K and N joints).",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "other_brace_width",
                "Width b_2 (or diameter D_2) of the other branch of a K or N joint; defaults to b_i.",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_height",
                "Height h_2 of the other branch; defaults to h_i.",
                unit="mm",
                symbol="h_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_thickness",
                "Wall thickness t_2 of the other branch of a K or N joint.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_angle",
                "Angle θ_2 between the other diagonal of a KT joint and the chord; defaults to θ_i.",
                unit="deg",
                symbol="θ_2",
                required=False,
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "other_brace_force",
                "Design axial force N_2 in the other diagonal of a KT joint (magnitude).",
                unit="kN",
                symbol="N_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "vertical_brace_width",
                "Width b_3 of the vertical of a KT joint; defaults to b_i.",
                unit="mm",
                symbol="b_3",
                required=False,
                **_POS,
            ),
            Param(
                "vertical_brace_height",
                "Height h_3 of the vertical of a KT joint; defaults to b_3.",
                unit="mm",
                symbol="h_3",
                required=False,
                **_POS,
            ),
            Param(
                "vertical_brace_angle",
                "Angle θ_3 between the vertical of a KT joint and the chord.",
                unit="deg",
                symbol="θ_3",
                default=90.0,
                default_reason="a vertical at right angles to the chord",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "vertical_brace_force",
                "Design axial force N_3 in the vertical of a KT joint (magnitude); 0 or empty checks a K joint.",
                unit="kN",
                symbol="N_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gap_shear",
                "Chord shear V in the gap of a K or N joint (the vertical component of either branch force).",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "chord_area",
                "Chord cross-section area A, for the gap axial capacity.",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "overlap_ratio",
                "Overlap ratio η_ov of an overlapped K or N joint, in percent.",
                symbol="η_ov",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "other_brace_yield_strength",
                "Yield strength f_yj of the overlapped branch; defaults to f_yi.",
                unit="MPa",
                symbol="f_yj",
                required=False,
                **_POS,
            ),
            Param(
                "brace_area",
                "Area A_i of the overlapping branch, for (13.4.2-28).",
                unit="mm**2",
                symbol="A_i",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_area",
                "Area A_j of the overlapped branch, for (13.4.2-28).",
                unit="mm**2",
                symbol="A_j",
                required=False,
                **_POS,
            ),
            Param(
                "brace_moment",
                "In-plane bending moment in the branch of a T joint (13.4.3).",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "brace_modulus",
                "Section modulus W_1 of the branch, for (13.4.3-6) when β > 0.85.",
                unit="mm**3",
                symbol="W_1",
                required=False,
                **_POS,
            ),
            Param(
                "reinforcement",
                "Local reinforcement of the chord (13.4.4): none, a plate on the chord face, or plates on the side walls.",
                kind="choice",
                choices=("none", "face_plate", "side_plates"),
                default="none",
                default_reason="the unstiffened joint of 13.4.2",
            ),
            Param(
                "plate_thickness",
                "Thickness t_p of the reinforcing plate.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
            Param("plate_width", "Width b_p of the face plate.", unit="mm", symbol="b_p", required=False, **_POS),
            Param(
                "plate_strength",
                "Design strength f_p of the face plate.",
                unit="MPa",
                symbol="f_p",
                required=False,
                **_POS,
            ),
            Param(
                "plate_length",
                "Length l_p of the face plate along the chord.",
                unit="mm",
                symbol="l_p",
                required=False,
                **_POS,
            ),
            Param(
                "brace_force",
                "Design axial force in the branch.",
                unit="kN",
                symbol="N_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("capacity", "Branch axial capacity N_ui at the joint, the least of the modes.", "kN", "N_ui"),
            Output(
                "governing_mode",
                "1 chord face, 2 chord side wall, 3 interpolated, 4 chord shear, 5 effective width, 6 punching shear, "
                "7 overlap.",
                "1",
            ),
            Output("utilization", "N_i/N_ui; for KT joints the larger of N_1/N_u1 and (13.4.2-29).", "1"),
            Output("kt_component_ratio", "(N_2·sinθ_2 + N_3·sinθ_3)/(N_u1·sinθ_1) (13.4.2-29).", "1"),
            Output("overlapped_capacity", "N_uj allowed in the overlapped branch by (13.4.2-28).", "kN", "N_uj"),
            Output("moment_capacity", "M_u1 of a T joint (13.4.3-4, -6, -8, -9).", "kN*m", "M_u1"),
            Output("axial_capacity_with_moment", "N*_u1 of a T joint (13.4.3-3 or 13.4.2).", "kN", "N*_u1"),
            Output("moment_interaction", "(13.4.3-1) or (13.4.3-2).", "1"),
            Output("required_plate_length", "l_p ≥ 2b/sinθ_i (13.4.4-4).", "mm", "l_p,req"),
            Output("required_plate_thickness", "t_p ≥ 4t_1 − t (13.4.4-5).", "mm", "t_p,req"),
            Output("plate_width_ratio", "β_p = b_i/b_p (13.4.4-3).", "1", "β_p", intermediate=True),
            Output("chord_stress_ratio", "n = σ/f (13.4.3-5).", "1", "n", intermediate=True),
            Output("overlap_effective_width", "b_ej (13.4.2-25).", "mm", "b_ej", intermediate=True),
            Output("overlap_capacity", "(13.4.2-24), (13.4.2-26) or (13.4.2-27).", "kN", "N_ov", intermediate=True),
            Output("chord_gap_capacity", "Axial capacity of the chord in the gap, (A − α_v·A_v)f.", "kN", "N_gap"),
            Output("width_ratio", "β.", "1", "β", intermediate=True),
            Output("chord_stress_factor", "ψ_n.", "1", "ψ_n", intermediate=True),
            Output("chord_face_capacity", "(13.4.2-1) or (13.4.2-15).", "kN", "N_face", intermediate=True),
            Output(
                "chord_side_wall_capacity",
                "(13.4.2-5), with (13.4.2-6) for X joints.",
                "kN",
                "N_wall",
                intermediate=True,
            ),
            Output("interpolated_capacity", "Linear in β between β = 0.85 and 1.0.", "kN", "N_int", intermediate=True),
            Output("chord_shear_capacity", "A_v·f_v/sinθ_i (13.4.2-16).", "kN", "N_shear", intermediate=True),
            Output("effective_width_capacity", "(13.4.2-11) or (13.4.2-17).", "kN", "N_eff", intermediate=True),
            Output("punching_shear_capacity", "(13.4.2-13) or (13.4.2-18).", "kN", "N_pun", intermediate=True),
            Output("effective_width", "b_ei (13.4.2-12).", "mm", "b_ei", intermediate=True),
            Output("side_wall_strength", "f_k (13.4.2-7 to -9).", "MPa", "f_k", intermediate=True),
            Output("side_wall_slenderness", "λ (13.4.2-10).", "1", "λ", intermediate=True),
            Output("stability_factor", "φ of the chord side wall.", "1", "φ", intermediate=True),
            Output("shear_area", "A_v = (2h + αb)t (13.4.2-19).", "mm**2", "A_v", intermediate=True),
            Output("gap_shear_factor", "α_v (13.4.2-22).", "1", "α_v", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "β ≤ 0.85: N_ui = 1.8(h_i/(b·C·sinθ_i) + 2)·t²f/(C·sinθ_i)·ψ_n,   C = (1 − β)^0.5",
            "ψ_n = 1.0 − 0.25σ/(β·f) (chord compressed),   1.0 (chord in tension)",
            "β = 1.0: N_ui = (2h_i/sinθ_i + 10t)·t·f_k/sinθ_i·ψ_n;   X: also 2h·t·f_v/sinθ_i",
            "f_k = f (tension),   0.8φf (T, Y),   (0.65 sinθ_i)φf (X);   λ = 1.73(h/t − 2)√(1/sinθ_i)",
            "N_ui = 2.0(h_i − 2t_i + b_ei)t_i·f_i,   b_ei = 10/(b/t)·t·f_y/(t_i·f_yi)·b_i ≤ b_i",
            "N_ui = 2.0(h_i/sinθ_i + b'_ei)·t·f_v/sinθ_i,   b'_ei = 10/(b/t)·b_i ≤ b_i",
            "K gap: N_ui = 8/sinθ_i·β·(b/(2t))^0.5·t²f·ψ_n,   A_v·f_v/sinθ_i",
            "K gap: N_ui = 2.0(h_i − 2t_i + (b_i + b_ei)/2)t_i·f_i",
            "K gap: N_ui = 2.0(h_i/sinθ_i + (b_i + b'_ei)/2)·t·f_v/sinθ_i   (β ≤ 1 − 2t/b)",
            "A_v = (2h + αb)t,   α = √(3t²/(3t² + 4a²))",
            "N = (A − α_v·A_v)f,   α_v = 1 − √(1 − (V/V_p)²),   V_p = A_v·f_v",
            "overlap 25–50%: N_ui = 2.0[(h_i − 2t_i)·η_ov/0.5 + (b_ei + b_ej)/2]t_i·f_i",
            "overlap 50–80%: 2.0(h_i − 2t_i + (b_ei + b_ej)/2)t_i·f_i;   80–100%: (b_i + b_ej)/2",
            "b_ej = 10/(b_j/t_j)·t_j·f_yj/(t_i·f_yi)·b_i ≤ b_i,   N_uj/(A_j·f_yj) ≤ N_ui/(A_i·f_yi)",
            "13.4.3: (N/N*_u1)² + (M/M_u1)² ≤ 1 (β ≤ 0.85, n ≤ 0.6),   else N/N*_u1 + M/M_u1 ≤ 1",
            "N*_u1 = t²f[(h_1/b)/(1 − β)·(2 − n²) + 4/√(1 − β)·(1 − n²)],   n = σ/f",
            "M_u1 = t²h_1·f(b/(2h_1) + 2/√(1 − β) + (h_1/b)/(1 − β))(1 − n²)",
            "β > 0.85: M_u1 = min([W_1 − (1 − b_e/b)b_1t_1(h_1 − t_1)]f_1,  M_wall)",
            "M_wall = 0.595t(h_1 + 5t)²(1 − 0.3n)f  (t ≤ 2.75 mm)",
            "M_wall = 0.0025t(t² − 26.8t + 304.6)(h_1 + 5t)²(1 − 0.3n)f  (t ≤ 14 mm)",
            "face plate, tension: N_ui = 1.8(h_i/(b_p·C_p·sinθ_i) + 2)·t_p²f_p/(C_p·sinθ_i)",
            "C_p = (1 − β_p)^0.5,   β_p = b_i/b_p",
            "face plate, compression (β_p ≤ 0.8): l_p ≥ 2b/sinθ_i,   t_p ≥ 4t_1 − t",
            "face plate, K gap: 13.4.2 with t_p for t and f_p for f",
            "side plates: t + t_p for t,   A_v = 2h(t + t_p)",
            "KT gap: K expressions with β = (b_1 + b_2 + b_3 + h_1 + h_2 + h_3)/(6b)",
            "KT: N_u1·sinθ_1 ≥ N_2·sinθ_2 + N_3·sinθ_3,   N_u1 ≥ N_1",
        ),
        assumptions=(
            "Between β = 0.85 and 1.0 the β ≤ 0.85 expression is evaluated at β = 0.85 and the β = 1.0 expression "
            "as given, and the capacity is interpolated linearly in β.",
            "The effective width limit (13.4.2-11) is applied for 0.85 ≤ β ≤ 1.0, as the commentary to 13.4.2 says "
            "for all joints with β ≥ 0.85; item 1 3) names it for 0.85 < β < 1.0.",
            "For X joints with θ_i < 90° and h ≥ h_i/cosθ_i the smaller of (13.4.2-5) and (13.4.2-6) is taken.",
            "The section class for φ of the chord side wall is not named in 13.4.2 and is entered by the user.",
            "For circular branches every N_ui expression uses D_i for b_i and h_i and is multiplied by π/4 (item 5).",
            "An overlap of exactly 100% uses (13.4.2-27), the expression for 80% ≤ η_ov < 100%.",
            "Face plate on a gapped K joint: t_p and f_p replace t and f in the chord face, effective width and "
            "punching shear expressions; the chord shear in the gap keeps the chord wall t.",
            "Face plates on T, Y and X joints are taken for β ≤ 0.85, where the chord face governs; for a "
            "compression branch the plate is only sized and the unreinforced capacity is reported.",
            "Side plates change the chord side wall expressions only: (13.4.2-5), (13.4.2-6), (13.4.2-10) and A_v.",
            "In 13.4.3 the branch axial force N is the design force entered as brace_force (0 when left empty), and "
            "the moment check is limited to T joints at 90°.",
            "KT joints: item 4 writes β ≤ (b_1 + b_2 + b_3 + h_1 + h_2 + h_3)/(6b); β is taken equal to that mean, "
            "the CIDECT form the commentary cites, and used in every K and N expression for branch 1.",
            "KT joints: branch 1 (brace_*) is the branch N_1 of figure 13.4.2 whose capacity N_u1 is checked, branch 2 "
            "(other_brace_*) the other diagonal and branch 3 (vertical_brace_*) the vertical; forces are entered as "
            "magnitudes, and the gap is the one the user takes between the two most loaded branches of opposite sign.",
        ),
        limitations=(
            "Overlapped KT joints are checked branch by branch with joint k_overlap; the welds (13.4.5) are not "
            "covered; reinforcement is not applied to overlapped or KT joints or circular branches.",
            "The range of table 13.4.1 is checked for branch 1 only; the vertical of a KT joint is not checked.",
            "Gapped K and N joints with a/b > 1.5(1 − β) are rejected: note 1 of table 13.4.1 checks them as T or "
            "Y joints.",
            "The detailing rules of 13.2 are checked by G-6406.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6406", "mechanical/G-6401", "mechanical/G-2302"),
        formula=_formula,
    )
)
