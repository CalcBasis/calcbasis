"""mechanical/G-6404 — capacity of a branch at an unstiffened circular hollow section joint, GB 50017-2017
clause 13.3.2 (X, T and Y, gapped and overlapped K, DY, DK and KT joints, punching shear), clause 13.3.4
(branch moments of T, Y and X joints) and clause 13.3.6 (chord with a wrapped reinforcing plate)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6404"
MODES = ("chord_plastification", "punching_shear", "overlap")

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="13.3.1, 13.3.2 items 1 to 8, 13.3.4, 13.3.6, expressions (13.3.2-1) to (13.3.2-31) and "
    "(13.3.4-1) to (13.3.4-10)",
    note="X joints: N_cX = 5.45/((1 − 0.81β)sinθ)·ψ_n·t²f, β = D_i/D, ψ_n = 1 − 0.3σ/f_y − 0.3(σ/f_y)² (1 when "
    "the chord is in tension on either side), N_tX = 0.78(D/t)^0.2·N_cX. T and Y joints: N_cT = 11.51/sinθ·(D/t)^0.2"
    "·ψ_n·ψ_d·t²f, ψ_d = 0.069 + 0.93β (β ≤ 0.7) or 2β − 0.68 (β > 0.7); N_tT = 1.4N_cT (β ≤ 0.6) or (2 − β)N_cT. "
    "Gapped K joints: N_cK = 11.51/sinθ_c·(D/t)^0.2·ψ_n·ψ_d·ψ_a·t²f, ψ_a = 1 + (2.19/(1 + 7.5a/D))(1 − 20.1/(6.6 + "
    "D/t))(1 − 0.77β); N_tK = sinθ_c/sinθ_t·N_cK. Overlapped K joints: N = (29/(ψ_q + 25.2) − 0.074)·A·f (A and f "
    "of the branch), ψ_q = β^η_ov·γ·τ^(0.8 − η_ov), γ = D/(2t), τ = t_i/t. Punching shear of T, Y, X and gapped K "
    "joints: N_si = π(1 + sinθ_i)/(2sin²θ_i)·t·D_i·f_v. Branch moments (13.3.4): M_iT = Q_x·Q_f·D_i·t²f/sinθ, Q_x = "
    "6.09βγ^0.42; M_oT = Q_y·Q_f·D_i·t²f/sinθ, Q_y = 3.2γ^(0.5β²); Q_f = 1 with the chord in tension on either side, "
    "else 1 − 0.3n_p − 0.3n_p², n_p = N_0p/(A·f_y) + M_0p/(W·f_y); for D_i ≤ D − 2t also M_i ≤ M_siT = (1 + "
    "3sinθ)/(4sin²θ)·D_i²·t·f_v and M_o ≤ M_soT = (3 + sinθ)/(4sin²θ)·D_i²·t·f_v; N/N_j + M_i/M_iT + M_o/M_oT ≤ 1. "
    "13.3.1: D_i/D and t_i/t between 0.2 and 1.0, θ ≥ 30°. 13.2.2: 25% ≤ η_ov = q/p ≤ 100%. 13.3.6: with a plate "
    "wrapped round half the chord (13.2.4 item 1) the capacity is (0.23τ_r^1.18·β^−0.68 + 1) times the unreinforced "
    "value for a compression branch and 1.13τ_r^0.59 times for a tension branch, τ_r = t_p/t; the commentary to "
    "13.2.4 gives the plate for β ≤ 0.7 and 13.2.4 a plate of at least 4 mm. DY joints (two compression branches): N_cDY = N_cX. DK "
    "joints, symmetric loads: N_1sinθ_1 + N_2sinθ_2 ≤ max(N_X1sinθ_1, N_X2sinθ_2) with N_cX or N_tX; antisymmetric "
    "loads: N_1 ≤ N_cK, N_2 ≤ N_tK and at section a-a √((ΣN_i·sinθ_i/V_pl)² + (N_a/N_pl)²) ≤ 1.0, V_pl = 2A·f_v/π, "
    "N_pl = π(D − t)t·f. Gapped KT joints, vertical in compression: N_1sinθ_1 + N_3sinθ_3 ≤ N_cK1·sinθ_1 and "
    "N_2sinθ_2 ≤ N_cK1·sinθ_1; vertical in tension also N_1 ≤ N_cK1; N_cK1 from the K joint expressions with β = "
    "(D_1 + D_2 + D_3)/(3D) in (13.3.2-11); N_1 the compression diagonal, N_2 the tension diagonal, N_3 the "
    "vertical. Method cited; text not reproduced. "
    "Formula images checked against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def _tube_area(d: float, t: float) -> float:
    return math.pi / 4.0 * (d**2 - (d - 2.0 * t) ** 2)


def _tube_modulus(d: float, t: float) -> float:
    return math.pi / (32.0 * d) * (d**4 - (d - 2.0 * t) ** 4)


def _moments(v, ctx, out, beta, gamma, n_j):
    """Branch moments of T, Y and X joints, 13.3.4."""
    d, t, f, fv, fy = (
        v["chord_diameter"],
        v["chord_thickness"],
        v["chord_design_strength"],
        v["chord_shear_strength"],
        v["chord_yield_strength"],
    )
    di = v["brace_diameter"]
    s = math.sin(math.radians(v["brace_angle"]))
    n0p = v["chord_axial_compression"] or 0.0
    m0p = v["chord_moment"] or 0.0
    if n0p > 0.0:
        n_p = n0p * 1e3 / (_tube_area(d, t) * fy) + m0p * 1e6 / (_tube_modulus(d, t) * fy)
        q_f = 1.0 - 0.3 * n_p - 0.3 * n_p**2
        out["chord_load_ratio"] = n_p
        if q_f <= 0.0:
            raise CalcError(
                "invalid_value",
                f"n_p = {n_p:.2f}: Q_f = 1 − 0.3n_p − 0.3n_p² is not positive, the chord is overloaded.",
                hint="Check the chord axial compression and moment.",
            )
    else:
        q_f = 1.0
    q_x = 6.09 * beta * gamma**0.42
    q_y = 3.2 * gamma ** (0.5 * beta**2)
    m_it = q_x * q_f * di * t**2 * f / s / 1e6
    m_ot = q_y * q_f * di * t**2 * f / s / 1e6
    out.update(
        in_plane_factor=q_x,
        out_of_plane_factor=q_y,
        chord_moment_factor=q_f,
        in_plane_moment_capacity=m_it,
        out_of_plane_moment_capacity=m_ot,
    )
    mi = v["in_plane_moment"] or 0.0
    mo = v["out_of_plane_moment"] or 0.0
    n = v["brace_force"] or 0.0
    inter = n / n_j + mi / m_it + mo / m_ot
    out["moment_interaction"] = inter
    if inter > 1.0:
        ctx.warn("interaction_fails", f"N/N_j + M_i/M_iT + M_o/M_oT = {inter:.2f} exceeds 1.0 (13.3.4-10).")
    if di <= d - 2.0 * t:
        m_sit = (1.0 + 3.0 * s) / (4.0 * s**2) * di**2 * t * fv / 1e6
        m_sot = (3.0 + s) / (4.0 * s**2) * di**2 * t * fv / 1e6
        out["in_plane_punching_moment"] = m_sit
        out["out_of_plane_punching_moment"] = m_sot
        ratio = max(mi / m_sit, mo / m_sot)
        out["moment_punching_ratio"] = ratio
        if ratio > 1.0:
            ctx.warn("moment_punching_fails", f"The branch moment is at {ratio:.2f} of the punching shear limit.")


MULTI = ("dy", "dk_symmetric", "dk_antisymmetric", "kt")


def _diameter(v, key, d):
    di = v[key] if v[key] is not None else v["brace_diameter"]
    if not 0.2 <= di / d <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{key}: D/D_chord = {di / d:.3f}, 13.3.1 requires 0.2 to 1.0.",
            hint="Use branch tubes within the range of 13.3.1.",
        )
    return di


def _multi(v, ctx, out, psi_n, psi_d):
    """DY, DK and KT joints, 13.3.2 items 5 to 7. Branch 1 is the branch entered as brace_*."""
    joint = v["joint"]
    d, t, f, fv = v["chord_diameter"], v["chord_thickness"], v["chord_design_strength"], v["chord_shear_strength"]
    d1 = v["brace_diameter"]
    s1 = math.sin(math.radians(v["brace_angle"]))
    n1 = v["brace_force"] or 0.0
    n2 = v["other_brace_force"] or 0.0
    root = (d / t) ** 0.2

    def x_joint(di, s, compression):
        n = 5.45 / ((1.0 - 0.81 * di / d) * s) * psi_n * t**2 * f
        return n if compression else 0.78 * root * n

    def k_comp(s_c, b_d, b_a):
        if v["gap"] is None:
            raise CalcError("missing_input", "A K, DK or KT joint needs the gap a.", hint="Enter gap.")
        pa = 1.0 + (2.19 / (1.0 + 7.5 * v["gap"] / d)) * (1.0 - 20.1 / (6.6 + d / t)) * (1.0 - 0.77 * b_a)
        pd = psi_d(b_d)
        out.update(diameter_factor=pd, gap_factor=pa)
        return 11.51 / s_c * root * psi_n * pd * pa * t**2 * f

    def other_angle():
        if v["other_brace_angle"] is None:
            raise CalcError(
                "missing_input",
                f"Joint {joint} needs the angle of the second branch.",
                hint="Enter other_brace_angle.",
            )
        return math.sin(math.radians(v["other_brace_angle"]))

    ratios = {}
    punch = math.pi * (1.0 + s1) / (2.0 * s1**2) * t * d1 * fv / 1e3
    out["punching_shear_capacity"] = punch
    if joint == "dy":
        if v["brace_force_sense"] != "compression":
            raise CalcError(
                "out_of_scope",
                "13.3.2 item 5 gives DY joints with both branches in compression.",
                hint="Use brace_force_sense compression.",
            )
        cap = x_joint(d1, s1, True) / 1e3
        ratios["branch"] = n1 / cap
    elif joint == "dk_symmetric":
        s2 = other_angle()
        d2 = _diameter(v, "other_brace_diameter", d)
        comp = v["brace_force_sense"] == "compression"
        n_x1, n_x2 = x_joint(d1, s1, comp) / 1e3, x_joint(d2, s2, comp) / 1e3
        cap = n_x1
        comp_cap = max(n_x1 * s1, n_x2 * s2)
        out["component_capacity"] = comp_cap
        ratios["component"] = (n1 * s1 + n2 * s2) / comp_cap
    elif joint == "dk_antisymmetric":
        s2 = other_angle()
        d2 = _diameter(v, "other_brace_diameter", d)
        b1 = d1 / d
        cap = k_comp(s1, b1, b1) / 1e3
        n_t = s1 / s2 * cap
        out["tension_capacity"] = n_t
        ratios["branch"] = n1 / cap
        ratios["tension_branch"] = n2 / n_t
        area = _tube_area(d, t)
        v_pl = 2.0 / math.pi * area * fv / 1e3
        n_pl = math.pi * (d - t) * t * f / 1e3
        na = v["chord_section_force"] or 0.0
        shear = math.sqrt(((n1 * s1 + n2 * s2) / v_pl) ** 2 + (na / n_pl) ** 2)
        out.update(chord_plastic_shear=v_pl, chord_plastic_axial=n_pl, section_interaction=shear)
        ratios["section"] = shear
    else:
        s2 = other_angle()
        d2 = _diameter(v, "other_brace_diameter", d)
        d3 = _diameter(v, "vertical_brace_diameter", d)
        s3 = math.sin(math.radians(v["vertical_brace_angle"]))
        n3 = v["vertical_brace_force"] or 0.0
        b_mean = (d1 + d2 + d3) / (3.0 * d)
        out["mean_width_ratio"] = b_mean
        cap = k_comp(s1, d1 / d, b_mean) / 1e3
        if v["vertical_force_sense"] == "compression":
            ratios["diagonals_vertical"] = (n1 * s1 + n3 * s3) / (cap * s1)
            ratios["tension_branch"] = n2 * s2 / (cap * s1)
        else:
            ratios["diagonals_vertical"] = (n1 * s1 + n3 * s3) / (cap * s1)
            ratios["tension_branch"] = n2 * s2 / (cap * s1)
            ratios["branch"] = n1 / cap
            if n3 == 0.0:
                ctx.warn(
                    "vertical_unloaded",
                    "With no force in the vertical the joint may be checked as a K joint without it (13.3.2 item 7); "
                    "the KT expressions are used here.",
                )
    out["capacity"] = min(cap, punch)
    out["governing_mode"] = 1.0 if cap <= punch else 2.0
    out["chord_plastification_capacity"] = cap
    ratios["punching"] = n1 / punch
    out["utilization"] = max(ratios.values())
    if out["utilization"] > 1.0:
        ctx.warn("joint_fails", f"The governing check of the joint is at {out['utilization']:.2f}.")
    return out


def _formula(v, ctx):
    joint = v["joint"]
    d, t, f, fy, fv = (
        v["chord_diameter"],
        v["chord_thickness"],
        v["chord_design_strength"],
        v["chord_yield_strength"],
        v["chord_shear_strength"],
    )
    di, ti = v["brace_diameter"], v["brace_thickness"]
    theta = v["brace_angle"]
    s = math.sin(math.radians(theta))
    compression = v["brace_force_sense"] == "compression"
    for name, ratio in (("D_i/D", di / d), ("t_i/t", ti / t)):
        if not 0.2 <= ratio <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{name} = {ratio:.3f}: 13.3.1 requires 0.2 to 1.0.",
                hint="Use branch and chord tubes within the range of 13.3.1.",
            )
    beta = di / d
    gamma = d / (2.0 * t)
    sigma = v["chord_compressive_stress"]
    psi_n = 1.0 - 0.3 * sigma / fy - 0.3 * (sigma / fy) ** 2
    if psi_n <= 0.0:
        raise CalcError(
            "invalid_value",
            f"σ/f_y = {sigma / fy:.2f}: ψ_n is not positive.",
            hint="Check the chord compressive stress σ.",
        )
    out = {"width_ratio": beta, "chord_slenderness": gamma, "chord_stress_factor": psi_n}
    reinforced = v["reinforcement"] == "wrapped_plate"
    if reinforced and joint != "t_y":
        raise CalcError(
            "out_of_scope",
            "13.3.6 was calibrated on T joints; reinforcement is taken for joint t_y only.",
            hint="Use joint t_y, or reinforcement none.",
        )
    moments = v["in_plane_moment"] is not None or v["out_of_plane_moment"] is not None
    if moments and joint not in ("t_y", "x"):
        raise CalcError(
            "out_of_scope",
            "The branch moment check of 13.3.4 covers T, Y and X joints.",
            hint="Leave the branch moments empty, or use joint t_y or x.",
        )

    def psi_d(b: float) -> float:
        return 0.069 + 0.93 * b if b <= 0.7 else 2.0 * b - 0.68

    if joint in MULTI:
        return _multi(v, ctx, out, psi_n, psi_d)
    candidates = {}
    if joint == "x":
        n_c = 5.45 / ((1.0 - 0.81 * beta) * s) * psi_n * t**2 * f
        candidates["chord_plastification"] = n_c if compression else 0.78 * (d / t) ** 0.2 * n_c
    elif joint == "t_y":
        pd = psi_d(beta)
        out["diameter_factor"] = pd
        n_c = 11.51 / s * (d / t) ** 0.2 * psi_n * pd * t**2 * f
        if compression:
            n = n_c
        else:
            n = 1.4 * n_c if beta <= 0.6 else (2.0 - beta) * n_c
        if reinforced:
            tp = v["plate_thickness"]
            if tp is None:
                raise CalcError(
                    "missing_input", "A reinforced joint needs the plate thickness t_p.", hint="Enter plate_thickness."
                )
            tau_r = tp / t
            k = 0.23 * tau_r**1.18 * beta**-0.68 + 1.0 if compression else 1.13 * tau_r**0.59
            out["plate_thickness_ratio"] = tau_r
            out["reinforcement_factor"] = k
            n *= k
            if k < 1.0:
                ctx.warn(
                    "plate_factor_below_one",
                    f"The factor of 13.3.6 is {k:.3f}, below 1: the plate as entered lowers the capacity.",
                )
            if tp < 4.0:
                ctx.warn("plate_too_thin", f"t_p = {tp:.1f} mm is below the 4 mm of 13.2.4 item 1.")
            if beta > 0.7:
                ctx.warn(
                    "plate_beta_high",
                    f"β = {beta:.3f}: the commentary to 13.2.4 gives the wrapped plate for β up to 0.7.",
                )
        candidates["chord_plastification"] = n
    else:
        other = v["other_brace_angle"]
        if other is None:
            raise CalcError(
                "missing_input",
                "A K joint needs the angle of the other branch.",
                hint="Enter other_brace_angle.",
            )
        s_other = math.sin(math.radians(other))
        if joint == "k_gap":
            if v["gap"] is None:
                raise CalcError("missing_input", "A gapped K joint needs the gap a.", hint="Enter gap.")
            dc = di if compression else (v["other_brace_diameter"] or di)
            bc = dc / d
            if not 0.2 <= bc <= 1.0:
                raise CalcError(
                    "out_of_scope",
                    f"D_c/D = {bc:.3f}: 13.3.1 requires 0.2 to 1.0.",
                    hint="Check other_brace_diameter.",
                )
            s_c, s_t = (s, s_other) if compression else (s_other, s)
            pd = psi_d(bc)
            pa = 1.0 + (2.19 / (1.0 + 7.5 * v["gap"] / d)) * (1.0 - 20.1 / (6.6 + d / t)) * (1.0 - 0.77 * bc)
            out.update(diameter_factor=pd, gap_factor=pa, compression_width_ratio=bc)
            n_c = 11.51 / s_c * (d / t) ** 0.2 * psi_n * pd * pa * t**2 * f
            candidates["chord_plastification"] = n_c if compression else s_c / s_t * n_c
        else:
            eta = v["overlap_ratio"]
            fi = v["brace_design_strength"]
            if eta is None or fi is None:
                raise CalcError(
                    "missing_input",
                    "An overlapped K joint needs the overlap ratio η_ov and the branch design strength.",
                    hint="Enter overlap_ratio (percent) and brace_design_strength.",
                )
            if not 25.0 <= eta <= 100.0:
                raise CalcError(
                    "out_of_scope",
                    f"η_ov = {eta:.0f}%: 13.2.2 requires 25% to 100%.",
                    hint="Use an overlap of 25% to 100%.",
                )
            e = eta / 100.0
            tau = ti / t
            psi_q = beta**e * gamma * tau ** (0.8 - e)
            out.update(overlap_factor=psi_q, thickness_ratio=tau)
            candidates["overlap"] = (29.0 / (psi_q + 25.2) - 0.074) * _tube_area(di, ti) * fi
    if joint != "k_overlap":
        candidates["punching_shear"] = math.pi * (1.0 + s) / (2.0 * s**2) * t * di * fv
    caps = {k: val / 1e3 for k, val in candidates.items()}
    mode = min(caps, key=caps.get)
    out["capacity"] = caps[mode]
    out["governing_mode"] = MODES.index(mode) + 1
    for k, val in caps.items():
        out[f"{k}_capacity"] = val
    if v["brace_force"] is not None:
        out["utilization"] = v["brace_force"] / out["capacity"]
        if out["utilization"] > 1.0:
            ctx.warn("joint_fails", f"The branch force is at {out['utilization']:.2f} of the joint capacity.")
    if moments:
        _moments(v, ctx, out, beta, gamma, out["capacity"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular hollow section joints: branch capacity, X, T, Y and K joints with branch moments (GB 50017)",
        version="1.1.0",
        summary=(
            "Capacity of a circular branch welded without stiffeners to a circular hollow section chord by GB "
            "50017-2017 13.3: X, T and Y joints and gapped K joints by chord plastification with the chord stress "
            "factor ψ_n, overlapped K joints by the overlap ratio, the punching shear check of 13.3.2 item 8, the "
            "in-plane and out-of-plane branch moment capacities of T, Y and X joints with the punching limits and "
            "the axial and moment interaction of 13.3.4, and the factor of 13.3.6 for a chord with a wrapped "
            "reinforcing plate, and DY, DK and KT joints (13.3.2 items 5 to 7) with the section check of "
            "antisymmetric DK joints. The range of 13.3.1 is checked."
        ),
        keywords=(
            "circular hollow section joint capacity",
            "CHS truss joint chord plastification",
            "圆钢管节点承载力",
            "圆管 直接焊接节点 支管承载力",
            "圆管 K形间隙节点",
            "圆钢管 相贯节点 受弯承载力",
        ),
        inputs=(
            Param(
                "joint",
                "Joint type: T or Y (t_y), X (x), gapped K (k_gap), overlapped K (k_overlap), DY (dy), DK with "
                "symmetric or antisymmetric loads (dk_symmetric, dk_antisymmetric) or gapped KT (kt).",
                kind="choice",
                choices=("t_y", "x", "k_gap", "k_overlap", "dy", "dk_symmetric", "dk_antisymmetric", "kt"),
            ),
            Param("chord_diameter", "Chord outside diameter D.", unit="mm", symbol="D", **_POS),
            Param("chord_thickness", "Chord wall thickness t.", unit="mm", symbol="t", **_POS),
            Param("chord_design_strength", "Design strength f of the chord.", unit="MPa", symbol="f", **_POS),
            Param("chord_shear_strength", "Shear design strength f_v of the chord.", unit="MPa", symbol="f_v", **_POS),
            Param("chord_yield_strength", "Yield strength f_y of the chord.", unit="MPa", symbol="f_y", **_POS),
            Param("brace_diameter", "Outside diameter D_i of the branch checked.", unit="mm", symbol="D_i", **_POS),
            Param("brace_thickness", "Wall thickness t_i of the branch checked.", unit="mm", symbol="t_i", **_POS),
            Param(
                "brace_angle",
                "Angle θ_i between the branch checked and the chord.",
                unit="deg",
                symbol="θ_i",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "brace_force_sense",
                "Branch checked in tension or compression.",
                kind="choice",
                choices=("compression", "tension"),
            ),
            Param(
                "chord_compressive_stress",
                "Smaller absolute axial compressive stress in the chord on the two sides of the joint; 0 when the "
                "chord is in tension on either side.",
                unit="MPa",
                symbol="σ",
                default=0.0,
                default_reason="ψ_n = 1, as for a chord in tension",
                hard_min=0.0,
            ),
            Param(
                "gap",
                "Gap a between the two branches on the chord surface (gapped K joints).",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "other_brace_angle",
                "Angle between the other branch of a K joint and the chord.",
                unit="deg",
                symbol="θ_j",
                required=False,
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "other_brace_diameter",
                "Outside diameter of the other branch of a gapped K joint; its compression branch sets β when the "
                "branch checked is in tension. Defaults to D_i.",
                unit="mm",
                symbol="D_j",
                required=False,
                **_POS,
            ),
            Param(
                "overlap_ratio",
                "Overlap ratio η_ov = q/p of an overlapped K joint, in percent.",
                symbol="η_ov",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "brace_design_strength",
                "Design strength f of the branch checked (overlapped K joints).",
                unit="MPa",
                symbol="f_i",
                required=False,
                **_POS,
            ),
            Param(
                "brace_force",
                "Design axial force N in the branch.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "other_brace_force",
                "Design axial force N_2 in the second branch (DK and KT joints).",
                unit="kN",
                symbol="N_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "vertical_brace_diameter",
                "Outside diameter D_3 of the vertical of a KT joint; defaults to D_i.",
                unit="mm",
                symbol="D_3",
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
                "Design axial force N_3 in the vertical of a KT joint.",
                unit="kN",
                symbol="N_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "vertical_force_sense",
                "Vertical of a KT joint in compression or tension.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the case of 13.3.2-28 and -29",
            ),
            Param(
                "chord_section_force",
                "Chord axial force N_a at section a-a of an antisymmetric DK joint.",
                unit="kN",
                symbol="N_a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "in_plane_moment",
                "In-plane bending moment M_i in the branch at the joint (13.3.4).",
                unit="kN*m",
                symbol="M_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "out_of_plane_moment",
                "Out-of-plane bending moment M_o in the branch at the joint (13.3.4).",
                unit="kN*m",
                symbol="M_o",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "chord_axial_compression",
                "Smaller absolute chord axial compression N_0p of the two sides; 0 or empty when the chord is in "
                "tension on either side (Q_f = 1).",
                unit="kN",
                symbol="N_0p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "chord_moment",
                "Absolute in-plane chord moment M_0p on the side of N_0p.",
                unit="kN*m",
                symbol="M_0p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "reinforcement",
                "Chord reinforcement: none, or a plate wrapped round half the chord (13.2.4 item 1, 13.3.6).",
                kind="choice",
                choices=("none", "wrapped_plate"),
                default="none",
                default_reason="the unstiffened joint of 13.3.2",
            ),
            Param(
                "plate_thickness",
                "Thickness t_p of the wrapped plate.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("capacity", "Branch capacity N_j at the joint, the least of the modes.", "kN", "N_j"),
            Output("governing_mode", "1 chord plastification, 2 punching shear, 3 overlap.", "1"),
            Output("utilization", "N/N_j.", "1"),
            Output("in_plane_moment_capacity", "M_iT (13.3.4-1).", "kN*m", "M_iT"),
            Output("out_of_plane_moment_capacity", "M_oT (13.3.4-7).", "kN*m", "M_oT"),
            Output("moment_interaction", "N/N_j + M_i/M_iT + M_o/M_oT (13.3.4-10).", "1"),
            Output("in_plane_punching_moment", "M_siT (13.3.4-6), for D_i ≤ D − 2t.", "kN*m", "M_siT"),
            Output("out_of_plane_punching_moment", "M_soT (13.3.4-9), for D_i ≤ D − 2t.", "kN*m", "M_soT"),
            Output("moment_punching_ratio", "max(M_i/M_siT, M_o/M_soT).", "1"),
            Output("reinforcement_factor", "Factor of 13.3.6 on the capacity.", "1", "k_r"),
            Output(
                "component_capacity",
                "max(N_X1·sinθ_1, N_X2·sinθ_2) of a symmetric DK joint (13.3.2-20, -22).",
                "kN",
                "N_Xi·sinθ_i",
            ),
            Output("tension_capacity", "N_tK of the tension branch of an antisymmetric DK joint.", "kN", "N_tK"),
            Output("section_interaction", "(13.3.2-25) at section a-a of an antisymmetric DK joint.", "1"),
            Output("chord_plastic_shear", "V_pl = 2A·f_v/π (13.3.2-26).", "kN", "V_pl", intermediate=True),
            Output("chord_plastic_axial", "N_pl = π(D − t)t·f (13.3.2-27).", "kN", "N_pl", intermediate=True),
            Output(
                "mean_width_ratio", "β = (D_1 + D_2 + D_3)/(3D) in ψ_a of a KT joint.", "1", "β_KT", intermediate=True
            ),
            Output(
                "chord_plastification_capacity",
                "(13.3.2-1, -4, -5, -8, -9, -10, -12).",
                "kN",
                "N_ch",
                intermediate=True,
            ),
            Output("punching_shear_capacity", "N_si (13.3.2-31).", "kN", "N_si", intermediate=True),
            Output("overlap_capacity", "(13.3.2-13) or (13.3.2-14).", "kN", "N_ov", intermediate=True),
            Output("width_ratio", "β = D_i/D.", "1", "β", intermediate=True),
            Output(
                "compression_width_ratio",
                "β of the compression branch of a gapped K joint.",
                "1",
                "β_c",
                intermediate=True,
            ),
            Output("chord_slenderness", "γ = D/(2t).", "1", "γ", intermediate=True),
            Output("thickness_ratio", "τ = t_i/t.", "1", "τ", intermediate=True),
            Output("chord_stress_factor", "ψ_n (13.3.2-3).", "1", "ψ_n", intermediate=True),
            Output("diameter_factor", "ψ_d (13.3.2-6, -7).", "1", "ψ_d", intermediate=True),
            Output("gap_factor", "ψ_a (13.3.2-11).", "1", "ψ_a", intermediate=True),
            Output("overlap_factor", "ψ_q (13.3.2-15).", "1", "ψ_q", intermediate=True),
            Output("in_plane_factor", "Q_x (13.3.4-2).", "1", "Q_x", intermediate=True),
            Output("out_of_plane_factor", "Q_y (13.3.4-8).", "1", "Q_y", intermediate=True),
            Output("chord_moment_factor", "Q_f (13.3.4-3, -4).", "1", "Q_f", intermediate=True),
            Output("chord_load_ratio", "n_p (13.3.4-5).", "1", "n_p", intermediate=True),
            Output("plate_thickness_ratio", "τ_r = t_p/t.", "1", "τ_r", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "X: N_cX = 5.45/((1 − 0.81β)sinθ)·ψ_n·t²f,   N_tX = 0.78(D/t)^0.2·N_cX",
            "β = D_i/D,   ψ_n = 1 − 0.3σ/f_y − 0.3(σ/f_y)²  (1 with the chord in tension)",
            "T, Y: N_cT = 11.51/sinθ·(D/t)^0.2·ψ_n·ψ_d·t²f",
            "ψ_d = 0.069 + 0.93β (β ≤ 0.7),   2β − 0.68 (β > 0.7)",
            "N_tT = 1.4N_cT (β ≤ 0.6),   (2 − β)N_cT (β > 0.6)",
            "K gap: N_cK = 11.51/sinθ_c·(D/t)^0.2·ψ_n·ψ_d·ψ_a·t²f,   N_tK = sinθ_c/sinθ_t·N_cK",
            "ψ_a = 1 + (2.19/(1 + 7.5a/D))(1 − 20.1/(6.6 + D/t))(1 − 0.77β)",
            "K overlap: N = (29/(ψ_q + 25.2) − 0.074)·A_i·f_i",
            "ψ_q = β^η_ov·γ·τ^(0.8 − η_ov),   γ = D/(2t),   τ = t_i/t",
            "N_si = π(1 + sinθ_i)/(2sin²θ_i)·t·D_i·f_v",
            "M_iT = Q_x·Q_f·D_i·t²f/sinθ,   Q_x = 6.09βγ^0.42",
            "M_oT = Q_y·Q_f·D_i·t²f/sinθ,   Q_y = 3.2γ^(0.5β²)",
            "Q_f = 1 − 0.3n_p − 0.3n_p²,   n_p = N_0p/(A·f_y) + M_0p/(W·f_y)",
            "M_siT = (1 + 3sinθ)/(4sin²θ)·D_i²·t·f_v,   M_soT = (3 + sinθ)/(4sin²θ)·D_i²·t·f_v",
            "N/N_j + M_i/M_iT + M_o/M_oT ≤ 1.0",
            "wrapped plate: k_r = 0.23τ_r^1.18·β^−0.68 + 1 (compression),   1.13τ_r^0.59 (tension)",
            "DY: N_cDY = N_cX",
            "DK symmetric: N_1sinθ_1 + N_2sinθ_2 ≤ max(N_X1sinθ_1, N_X2sinθ_2)",
            "DK antisymmetric: N_1 ≤ N_cK,   N_2 ≤ N_tK",
            "√((ΣN_i·sinθ_i/V_pl)² + (N_a/N_pl)²) ≤ 1,   V_pl = 2A·f_v/π,   N_pl = π(D − t)t·f",
            "KT: N_1sinθ_1 + N_3sinθ_3 ≤ N_cK1·sinθ_1,   N_2sinθ_2 ≤ N_cK1·sinθ_1",
            "KT, vertical in tension: also N_1 ≤ N_cK1;   ψ_a with β = (D_1 + D_2 + D_3)/(3D)",
        ),
        assumptions=(
            "The punching shear capacity of 13.3.2 item 8 is taken with the chord plastification capacity, and the "
            "smaller is N_j.",
            "In a gapped K joint β, ψ_d and ψ_a are those of the compression branch: D_i when the branch checked is in "
            "compression, otherwise the other branch diameter.",
            "In an overlapped K joint β and τ are those of the branch checked, η_ov is used as a fraction in ψ_q, and "
            "A_i is computed from D_i and t_i.",
            "The chord area A and section modulus W of (13.3.4-5) are computed from D and t.",
            "Q_f = 1 when N_0p is empty or 0, which 13.3.4 gives for a chord in tension on either side.",
            "In (13.3.4-10) N_j is the governing capacity of 13.3.2 (with the factor of 13.3.6 when reinforced) and N "
            "is 0 when brace_force is empty.",
            "The factor of 13.3.6 is applied to the chord plastification capacity of T and Y joints only, the joints "
            "on which it was calibrated; the punching shear check keeps the chord wall t, and the moment capacities "
            "are not factored.",
            "DY, DK and KT joints: branch 1 is the branch entered as brace_* (the compression branch of an "
            "antisymmetric DK or KT joint, N_1 in the figures), branch 2 the other diagonal and branch 3 the vertical; "
            "the punching shear check is made for branch 1.",
            "DK antisymmetric: ΣN_i·sinθ_i in (13.3.2-25) is taken as N_1·sinθ_1 + N_2·sinθ_2, and N_cK, N_tK as for a "
            "gapped K joint with branch 1 in compression.",
            "KT: N_cK1 is (13.3.2-10) with θ_1 and ψ_d of branch 1, and ψ_a with β = (D_1 + D_2 + D_3)/(3D); with the "
            "vertical in tension (13.3.2-28) and (13.3.2-29) are checked as well as (13.3.2-30), with force "
            "magnitudes.",
        ),
        limitations=(
            "Spatial joints (13.3.3) and curved chords (13.3.5) are not covered.",
            "Rectangular branches on a circular chord (13.3.7) and the welds (13.3.8, 13.3.9) are not covered; the "
            "detailing rules of 13.2 are checked by G-6406.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6405", "mechanical/G-6406", "mechanical/G-6401"),
        formula=_formula,
    )
)
