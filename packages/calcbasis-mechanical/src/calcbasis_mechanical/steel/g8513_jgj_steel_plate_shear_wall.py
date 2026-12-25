"""mechanical/G-8513 — unstiffened steel plate shear wall, JGJ 99-2015 appendix B.2: shear buckling, post-buckling
shear, forces on the boundary beam, gravity and bending stresses and their interaction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8513"
CLAMPING = 1.23
GRAVITY_LIMIT = 0.3
STIFFENER_RIGIDITY = 60.0
SUBPANEL_LIMIT = {"open": 220.0, "closed": 250.0}

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

JGJ_99 = Source(
    title="JGJ 99-2015, Technical specification for steel structure of tall building (高层民用建筑钢结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Appendix B.1 to B.5, expressions (B.2.1-1) to (B.2.7), (B.3.2-1) to (B.3.4-3), (B.4.1-1) to (B.4.3-3) "
    "and (B.5.1-1) to (B.5.5-2)",
    note="Unstiffened wall not carrying gravity load: τ ≤ φ_s·f_v with φ_s = 1/(0.738 + λ_s⁶)^(1/3) ≤ 1, "
    "λ_s = √(f_y/(√3·τ_cr0)), τ_cr0 = k_ss0·π²E/(12(1 − ν²))·(t/a_s)², k_ss0 = 6.5 + 5/(h_s/a_s)² for h_s/a_s ≥ 1 "
    "and 5 + 6.5/(h_s/a_s)² for h_s/a_s ≤ 1. With post-buckling strength: τ ≤ φ_sp·f_v, φ_sp = 1/(0.552 + "
    "λ_s^3.6)^(1/3) ≤ 1, the shear under the characteristic combination still within φ_s·f_v, beam compression "
    "N = (φ_sp − φ_s)·a_s·t·f_v and uniform tension-field load q_s = (φ_sp − φ_s)·t·f_v; vertical stiffeners "
    "(φ_sp − φ_s)·a_x·t·f_v and γ = E·I_sy/(D·a_x) ≥ 60, D = Et³/(12(1 − ν²)). Gravity stress σ_G ≤ 0.3·φ_σ·f, "
    "φ_σ = 1/(1 + λ_σ^2.4)^0.833, λ_σ = √(f_y/σ_cr0), σ_cr0 = k_σ0·π²E/(12(1 − ν²))·(t/a_s)², "
    "k_σ0 = χ·(a_s/h_s + h_s/a_s)², χ = 1.23. Bending σ_b ≤ φ_bs·f, φ_bs = 1/(0.738 + λ_b⁶)^(1/3) ≤ 1, "
    "λ_b = √(f_y/σ_bcr0), σ_bcr0 = k_b0·π²E/(12(1 − ν²))·(t/a_s)², k_b0 = 11h_s²/a_s² + 14 + 2.2a_s²/h_s². "
    "Interaction (τ/(φ_s·f_v))² + (σ_b/(φ_bs·f))² + σ_G/(φ_σ·f) ≤ 1 (B.2.5). σ_G = ΣN_i/(ΣA_i + A_s) (B.2.7). "
    "Vertical stiffeners (B.3): γ = E·I_sy/(D·a_x), a_x = a_s/(n_v + 1) (clear width for closed stiffeners); "
    "k_τp = χ[5.34 + 4/(h_s/a_x)²] (h_s/a_x ≥ 1) or χ[4 + 5.34/(h_s/a_x)²], χ 1.23 closed and 1.0 open; τ_cr = "
    "k_τp·π²E/(12(1 − ν²))·(t/a_x)² for γ ≥ γ_τth, otherwise k_ss = k_ss0·a_x²/a_s² + (k_τp − k_ss0·a_x²/a_s²)·"
    "(γ/γ_τth)^0.6 with (t/a_x)²; γ_τth = 6η_v(7β² − 5) ≥ 6 for 0.8 ≤ β = h_s/a_x ≤ 5, η_v = 0.42 + 0.58/[1 + "
    "5.42(J_sy/I_sy)^2.6]^0.77; σ_crp with k_pan = 4χ, σ_cr = σ_cr0 + (σ_crp − σ_cr0)·γ/γ_σth, γ_σth = 1.5(1 + "
    "1/n_v)[k_pan(n_v + 1)² − k_σ0]·h_s²/a_s²; σ_bcrp with k_bpan = 4 + 2β_σ + 2β_σ³, interpolated the same way. "
    "Horizontal stiffeners (B.4): γ_x = E·I_sx/(D·a_y), a_y = h_s/(n_h + 1); k_τp as above with a_y/a_s and "
    "(t/a_s)²; γ_τth,h = 6η_h(7β_h² − 4) ≥ 5 for 0.8 ≤ β_h = a_s/a_y ≤ 5; k_ss = k_ss0 + (k_τp − k_ss0)(γ/γ_τth,h)^0.6; "
    "σ_crp with k_pan = (a_s/a_y + a_y/a_s)², K_bpan = 11(a_y/a_s)² + 14 + 2.2(a_s/a_y)², both interpolated with "
    "(γ_x/γ_x0)^0.6, γ_x0 = 0.3(1 + cos(π/(n_h + 1)))(1 + a_s²/a_y²)². The stability of a stiffened panel then "
    "follows B.2.1, B.2.3, B.2.4 and B.2.5 with these critical stresses (B.3.5, B.4.4). "
    "Both ways (B.5): (a_x + a_y)/t ≤ 220 (open stiffeners) or 250 (closed); with γ_x = E·I_sx/(D·a_y) ≥ 33η_h and "
    "γ_y = E·I_sy/(D·a_x) ≥ 40η_v only the sub-panels are checked; otherwise τ_cr = τ_cr0 + (τ_crp − τ_cr0)·"
    "[γ_av/(36.33√(η_v·η_h))]^0.7 ≤ τ_crp, γ_av = √(γ_x·γ_y); σ_ycr = π²/(a_s²t)·(h_s²/a_s²·D_x + 2D_xy + "
    "D_y·a_s²/h_s²) for h_s/a_s < (D_y/D_x)^0.25, else 2π²/(a_s²t)·(√(D_x·D_y) + D_xy); D_x = D + E·I_sx/a_y, "
    "D_y = D + E·I_sy/a_x, D_xy = D + ½(G·J_sx/a_x + G·J_sy/a_y) as printed; σ_bcr = 6π²/(a_s²t)·(a_s²/h_s²·D_y + "
    "2D_xy + D_x·h_s²/a_s²) for h_s/a_s < ⅔(D_y/D_x)^0.25, else 12π²/(a_s²t)·(√(D_x·D_y) + D_xy). "
    "Method cited; text not reproduced. Formula images checked against a public online copy of JGJ 99-2015 on "
    "2026-12-21.",
)


def _stability(lam: float, base: float, power: float) -> float:
    return min(1.0, 1.0 / (base + lam**power) ** (1.0 / 3.0))


def _stiffened(v, ctx, k_s0, k_sig0, tau_cr0, sig_cr0, sig_bcr0):
    """Critical stresses of a panel with vertical (B.3) or horizontal (B.4) stiffeners."""
    a, h, t, e, nu = v["width"], v["height"], v["thickness"], v["elastic_modulus"], v["poisson_ratio"]
    n, inertia, torsion = v["stiffener_count"], v["stiffener_inertia"], v["stiffener_torsion"]
    if n is None or inertia is None or torsion is None:
        raise CalcError(
            "missing_input",
            "A stiffened panel needs the number of stiffeners, their second moment of area and torsion constant.",
            hint="Enter stiffener_count, stiffener_inertia and stiffener_torsion.",
        )
    chi = CLAMPING if v["stiffener_section"] == "closed" else 1.0
    d = e * t**3 / (12.0 * (1.0 - nu**2))
    unit = math.pi**2 * e / (12.0 * (1.0 - nu**2))
    eta = 0.42 + 0.58 / (1.0 + 5.42 * (torsion / inertia) ** 2.6) ** 0.77
    out = {"torsion_factor": eta}
    if v["stiffeners"] == "vertical":
        ax = v["stiffener_spacing"] if v["stiffener_spacing"] is not None else a / (n + 1)
        beta = h / ax
        if not 0.8 <= beta <= 5.0:
            raise CalcError(
                "out_of_scope",
                f"h_s/a_x = {beta:.2f} is outside 0.8 to 5, the range of (B.3.2-6).",
                hint="Change the number of stiffeners or the panel height.",
            )
        gamma = e * inertia / (d * ax)
        k_rp = chi * (5.34 + 4.0 / beta**2) if beta >= 1.0 else chi * (4.0 + 5.34 / beta**2)
        g_th = max(6.0, 6.0 * eta * (7.0 * beta**2 - 5.0))
        sub = unit * (t / ax) ** 2
        if gamma >= g_th:
            tau_cr = k_rp * sub
        else:
            base = k_s0 * ax**2 / a**2
            tau_cr = (base + (k_rp - base) * (gamma / g_th) ** 0.6) * sub
        k_pan = 4.0 * chi
        g_sth = 1.5 * (1.0 + 1.0 / n) * (k_pan * (n + 1) ** 2 - k_sig0) * h**2 / a**2
        sig_crp = k_pan * sub
        bs = v["panel_stress_gradient"]
        sig_bcrp = (4.0 + 2.0 * bs + 2.0 * bs**3) * sub
        frac = min(1.0, gamma / g_sth) if g_sth > 0.0 else 1.0
        sig_cr = sig_cr0 + (sig_crp - sig_cr0) * frac
        sig_bcr = sig_bcr0 + (sig_bcrp - sig_bcr0) * frac
        out.update(
            stiffener_rigidity=gamma, shear_threshold_rigidity=g_th, compression_threshold_rigidity=g_sth,
            panel_shear_coefficient=k_rp, panel_spacing=ax,
        )  # fmt: skip
    else:
        ay = v["stiffener_spacing"] if v["stiffener_spacing"] is not None else h / (n + 1)
        beta = a / ay
        if not 0.8 <= beta <= 5.0:
            raise CalcError(
                "out_of_scope",
                f"a_s/a_y = {beta:.2f} is outside 0.8 to 5, the range of (B.4.1-4).",
                hint="Change the number of stiffeners or the panel width.",
            )
        gamma = e * inertia / (d * ay)
        r = ay / a
        k_rp = chi * (5.34 + 4.0 / r**2) if r >= 1.0 else chi * (4.0 + 5.34 / r**2)
        g_th = max(5.0, 6.0 * eta * (7.0 * beta**2 - 4.0))
        whole = unit * (t / a) ** 2
        k_ss = k_rp if gamma >= g_th else k_s0 + (k_rp - k_s0) * (gamma / g_th) ** 0.6
        tau_cr = k_ss * whole
        g_x0 = 0.3 * (1.0 + math.cos(math.pi / (n + 1))) * (1.0 + a**2 / ay**2) ** 2
        frac = min(1.0, gamma / g_x0) ** 0.6
        sig_crp = (a / ay + ay / a) ** 2 * whole
        sig_bcrp = (11.0 * r**2 + 14.0 + 2.2 / r**2) * whole
        sig_cr = sig_cr0 + (sig_crp - sig_cr0) * frac
        sig_bcr = sig_bcr0 + (sig_bcrp - sig_bcr0) * frac
        out.update(
            stiffener_rigidity=gamma, shear_threshold_rigidity=g_th, compression_threshold_rigidity=g_x0,
            panel_shear_coefficient=k_rp, panel_spacing=ay,
        )  # fmt: skip
    if gamma < g_th:
        ctx.warn(
            "stiffener_below_threshold",
            f"γ = {gamma:.1f} is below the threshold {g_th:.1f}: the shear buckling stress is interpolated "
            "between the unstiffened plate and the sub-panel.",
        )
    return tau_cr, sig_cr, sig_bcr, out


def _both_ways(v, ctx, tau_cr0):
    """Critical stresses of a panel with vertical and horizontal stiffeners (B.5)."""
    a, h, t, e, nu = v["width"], v["height"], v["thickness"], v["elastic_modulus"], v["poisson_ratio"]
    n_v, i_y, j_y = v["stiffener_count"], v["stiffener_inertia"], v["stiffener_torsion"]
    n_h, i_x, j_x = (
        v["horizontal_stiffener_count"],
        v["horizontal_stiffener_inertia"],
        v["horizontal_stiffener_torsion"],
    )
    if None in (n_v, i_y, j_y, n_h, i_x, j_x):
        raise CalcError(
            "missing_input",
            "A panel stiffened both ways needs the count, second moment of area and torsion constant of the "
            "vertical and of the horizontal stiffeners.",
            hint="Enter stiffener_count, stiffener_inertia, stiffener_torsion and the horizontal_stiffener_ inputs.",
        )
    ax = v["stiffener_spacing"] if v["stiffener_spacing"] is not None else a / (n_v + 1)
    ay = v["horizontal_stiffener_spacing"] if v["horizontal_stiffener_spacing"] is not None else h / (n_h + 1)
    if ax >= a or ay >= h:
        raise CalcError(
            "invalid_value",
            "The stiffener spacing should be less than the panel width (a_x) and height (a_y).",
            hint="Check stiffener_spacing and horizontal_stiffener_spacing.",
        )
    unit = math.pi**2 * e / (12.0 * (1.0 - nu**2))
    d = e * t**3 / (12.0 * (1.0 - nu**2))
    g = e / (2.0 * (1.0 + nu))
    slender = (ax + ay) / t
    limit = SUBPANEL_LIMIT[v["stiffener_section"]]
    if slender > limit:
        ctx.warn(
            "subpanel_slender",
            f"(a_x + a_y)/t = {slender:.0f} exceeds {limit:.0f} for {v['stiffener_section']} stiffeners (B.5.1).",
        )
    r = ay / ax
    k_sp = 6.5 + 5.0 / r**2 if r >= 1.0 else 5.0 + 6.5 / r**2
    sub = unit * (t / ax) ** 2
    tau_crp = k_sp * sub
    sig_crp = CLAMPING * (ax / ay + ay / ax) ** 2 * sub
    eta_v = 0.42 + 0.58 / (1.0 + 5.42 * (j_y / i_y) ** 2.6) ** 0.77
    eta_h = 0.42 + 0.58 / (1.0 + 5.42 * (j_x / i_x) ** 2.6) ** 0.77
    g_x = e * i_x / (d * ay)
    g_y = e * i_y / (d * ax)
    g_av = math.sqrt(g_x * g_y)
    lim_x, lim_y = 33.0 * eta_h, 40.0 * eta_v
    dx = d + e * i_x / ay
    dy = d + e * i_y / ax
    dxy = d + 0.5 * (g * j_x / ax + g * j_y / ay)
    ratio = h / a
    q = (dy / dx) ** 0.25
    if ratio < q:
        sig_y = math.pi**2 / (a**2 * t) * (ratio**2 * dx + 2.0 * dxy + dy / ratio**2)
    else:
        sig_y = 2.0 * math.pi**2 / (a**2 * t) * (math.sqrt(dx * dy) + dxy)
    if ratio < 2.0 / 3.0 * q:
        sig_b = 6.0 * math.pi**2 / (a**2 * t) * (dy / ratio**2 + 2.0 * dxy + dx * ratio**2)
    else:
        sig_b = 12.0 * math.pi**2 / (a**2 * t) * (math.sqrt(dx * dy) + dxy)
    rigid = g_x >= lim_x and g_y >= lim_y
    if rigid:
        tau_cr, sig_cr = tau_crp, sig_crp
    else:
        tau_cr = min(tau_crp, tau_cr0 + (tau_crp - tau_cr0) * (g_av / (36.33 * math.sqrt(eta_v * eta_h))) ** 0.7)
        sig_cr = min(sig_y, sig_crp)
        ctx.warn(
            "stiffener_below_threshold",
            f"γ_x = {g_x:.1f} (limit 33η_h = {lim_x:.1f}) and γ_y = {g_y:.1f} (limit 40η_v = {lim_y:.1f}) do not "
            "both meet (B.5.2): the panel is checked with the orthotropic critical stresses of B.5.3 and B.5.4.",
        )
    sig_bcr = min(sig_b, sig_crp)
    out = {
        "stiffener_rigidity": g_y,
        "horizontal_stiffener_rigidity": g_x,
        "average_rigidity": g_av,
        "vertical_rigidity_limit": lim_y,
        "horizontal_rigidity_limit": lim_x,
        "torsion_factor": eta_v,
        "horizontal_torsion_factor": eta_h,
        "panel_spacing": ax,
        "horizontal_panel_spacing": ay,
        "subpanel_slenderness": slender,
        "subpanel_shear_buckling_stress": tau_crp,
        "subpanel_compression_buckling_stress": sig_crp,
        "orthotropic_compression_buckling_stress": sig_y,
        "orthotropic_bending_buckling_stress": sig_b,
        "rigid_stiffeners": 1.0 if rigid else 0.0,
    }
    return tau_cr, sig_cr, sig_bcr, out


def _formula(v, ctx):
    a, h, t = v["width"], v["height"], v["thickness"]
    fy, f, fv, e, nu = (
        v["yield_strength"],
        v["design_strength"],
        v["shear_strength"],
        v["elastic_modulus"],
        v["poisson_ratio"],
    )
    if fv >= fy or f > fy:
        raise CalcError(
            "invalid_value",
            "The design strengths f and f_v should be below the yield strength f_y.",
            hint="Check the strengths: f_v is the shear design strength and f the tension and compression design strength.",
        )
    ratio = h / a
    plate = math.pi**2 * e / (12.0 * (1.0 - nu**2)) * (t / a) ** 2
    k_s = 6.5 + 5.0 / ratio**2 if ratio >= 1.0 else 5.0 + 6.5 / ratio**2
    k_sig = CLAMPING * (a / h + h / a) ** 2
    k_b = 11.0 * ratio**2 + 14.0 + 2.2 / ratio**2
    tau_cr, sig_cr, sig_bcr = k_s * plate, k_sig * plate, k_b * plate
    extra_out = {}
    if v["stiffeners"] != "none":
        if v["post_buckling"] == "yes":
            raise CalcError(
                "invalid_value",
                "Stiffened panels are checked without post-buckling strength (B.3.1, B.5.1).",
                hint="Set post_buckling to no for a stiffened panel, or stiffeners to none.",
            )
        if v["stiffeners"] == "both":
            tau_cr, sig_cr, sig_bcr, extra_out = _both_ways(v, ctx, tau_cr)
        else:
            tau_cr, sig_cr, sig_bcr, extra_out = _stiffened(v, ctx, k_s, k_sig, tau_cr, sig_cr, sig_bcr)
    lam_s = math.sqrt(fy / (math.sqrt(3.0) * tau_cr))
    phi_s = _stability(lam_s, 0.738, 6.0)
    out = {
        "shear_buckling_coefficient": k_s,
        "elastic_shear_buckling_stress": tau_cr,
        "shear_slenderness": lam_s,
        "shear_stability_factor": phi_s,
    }
    tau = v["shear_stress"]
    if v["post_buckling"] == "yes":
        phi_sp = _stability(lam_s, 0.552, 3.6)
        out["post_buckling_factor"] = phi_sp
        out["shear_resistance"] = phi_sp * fv
        extra = max(0.0, phi_sp - phi_s)
        out["beam_compression"] = extra * a * t * fv / 1e3
        out["tension_field_load"] = extra * t * fv
        if v["service_shear_stress"] is None:
            ctx.warn(
                "service_shear",
                "With post-buckling strength the shear under the characteristic combination must still satisfy "
                f"τ_k ≤ φ_s·f_v = {phi_s * fv:.1f} MPa; enter service_shear_stress to check it.",
            )
        else:
            out["service_shear_ratio"] = v["service_shear_stress"] / (phi_s * fv)
            if out["service_shear_ratio"] > 1.0:
                ctx.warn(
                    "service_buckling",
                    f"The characteristic shear is at {out['service_shear_ratio']:.2f} of φ_s·f_v: the plate buckles "
                    "under service load.",
                )
        if v["stiffener_spacing"] is not None:
            ax = v["stiffener_spacing"]
            out["stiffener_force"] = extra * ax * t * fv / 1e3
            if v["stiffener_inertia"] is not None:
                d = e * t**3 / (12.0 * (1.0 - nu**2))
                out["stiffener_rigidity"] = e * v["stiffener_inertia"] / (d * ax)
                if out["stiffener_rigidity"] < STIFFENER_RIGIDITY:
                    ctx.warn(
                        "stiffener_flexible",
                        f"γ = E·I_sy/(D·a_x) = {out['stiffener_rigidity']:.1f} is below 60 (B.2.2-6).",
                    )
        ctx.warn(
            "boundary_members",
            "Add the beam compression and the tension-field load q_s on the beams, and its horizontal component on "
            "the boundary columns, to their other actions.",
        )
    else:
        out["shear_resistance"] = phi_s * fv
    out["shear_ratio"] = tau / out["shear_resistance"]
    if out["shear_ratio"] > 1.0:
        ctx.warn("shear_fails", f"The shear stress is at {out['shear_ratio']:.2f} of the resistance.")

    sigma_g = v["gravity_stress"]
    if sigma_g is None and v["column_axial_sum"] is not None:
        if v["column_area_sum"] is None:
            raise CalcError(
                "missing_input",
                "σ_G from (B.2.7) needs the sum of the boundary column areas.",
                hint="Enter column_area_sum with column_axial_sum, or enter gravity_stress directly.",
            )
        sigma_g = v["column_axial_sum"] * 1e3 / (v["column_area_sum"] + a * t)
    lam_sig = math.sqrt(fy / sig_cr)
    phi_sig = 1.0 / (1.0 + lam_sig**2.4) ** 0.833
    out["compression_stability_factor"] = phi_sig
    out["compression_buckling_coefficient"] = k_sig
    lam_b = math.sqrt(fy / sig_bcr)
    phi_b = _stability(lam_b, 0.738, 6.0)
    out["bending_stability_factor"] = phi_b
    out["bending_buckling_coefficient"] = k_b
    out["elastic_compression_buckling_stress"] = sig_cr
    out["elastic_bending_buckling_stress"] = sig_bcr
    out.update(extra_out)
    sigma_b = v["bending_stress"]
    if sigma_g is not None:
        out["gravity_stress"] = sigma_g
        out["gravity_ratio"] = sigma_g / (GRAVITY_LIMIT * phi_sig * f)
        if out["gravity_ratio"] > 1.0:
            ctx.warn(
                "gravity_stress",
                f"σ_G = {sigma_g:.1f} MPa exceeds 0.3·φ_σ·f = {GRAVITY_LIMIT * phi_sig * f:.1f} MPa (B.2.3-1).",
            )
    if sigma_b > 0.0:
        out["bending_ratio"] = sigma_b / (phi_b * f)
        if out["bending_ratio"] > 1.0:
            ctx.warn("bending_fails", f"The bending stress is at {out['bending_ratio']:.2f} of φ_bs·f (B.2.4-1).")
    if sigma_b > 0.0 or (sigma_g or 0.0) > 0.0:
        out["interaction"] = (tau / (phi_s * fv)) ** 2 + (sigma_b / (phi_b * f)) ** 2 + (sigma_g or 0.0) / (phi_sig * f)
        if out["interaction"] > 1.0:
            ctx.warn("interaction_fails", f"The interaction (B.2.5) is {out['interaction']:.2f}, above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel plate shear wall: shear buckling, post-buckling strength and stiffened panels (JGJ 99)",
        version="1.1.0",
        summary=(
            "Checks an unstiffened steel plate shear wall panel by JGJ 99-2015 appendix B.2: shear with the "
            "elastic-plastic buckling factor φ_s or, when post-buckling strength is used, φ_sp, with the compression "
            "and tension-field load this adds to the boundary beams and the demand on vertical stiffeners; the "
            "gravity compressive stress limit 0.3·φ_σ·f, the bending stress limit φ_bs·f and their interaction "
            "(B.2.5). Panels with vertical (B.3) or horizontal (B.4) stiffeners use the critical stresses raised by "
            "the stiffeners, interpolated by the stiffener rigidity against its threshold; panels stiffened both "
            "ways (B.5) check the sub-panels when the stiffeners meet the rigidity limits, and otherwise use the "
            "orthotropic plate critical stresses."
        ),
        keywords=(
            "steel plate shear wall",
            "unstiffened steel plate shear wall buckling",
            "plate shear wall tension field beam force",
            "SPSW post-buckling shear",
            "stiffened steel plate shear wall",
            "钢板剪力墙",
            "非加劲钢板剪力墙 屈曲后强度",
            "钢板剪力墙 拉力场 横梁压力",
            "高层钢结构 钢板墙 抗剪稳定",
            "加劲钢板剪力墙 加劲肋刚度",
            "双向加劲钢板剪力墙",
        ),
        inputs=(
            Param("width", "Width of the wall panel between the boundary columns.", unit="mm", symbol="a_s", **_POS),
            Param("height", "Height of the wall panel between the boundary beams.", unit="mm", symbol="h_s", **_POS),
            Param("thickness", "Plate thickness.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the plate steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "design_strength",
                "Tension and compression design strength of the plate.",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param("shear_strength", "Shear design strength of the plate.", unit="MPa", symbol="f_v", **_POS),
            Param("shear_stress", "Design shear stress in the plate, V/(a_s·t).", unit="MPa", symbol="τ", hard_min=0.0),
            Param(
                "post_buckling",
                "Use the post-buckling shear strength (B.2.2): yes or no (B.2.1).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="B.2.1 without post-buckling strength is the basic check",
            ),
            Param(
                "stiffeners",
                "Stiffening of the panel: none (B.2), vertical stiffeners only (B.3), horizontal stiffeners only "
                "(B.4) or both ways (B.5; the stiffener_ inputs then describe the vertical stiffeners).",
                kind="choice",
                choices=("none", "vertical", "horizontal", "both"),
                default="none",
                default_reason="the unstiffened panel of B.2",
            ),
            Param(
                "stiffener_count",
                "Number of stiffeners n_v or n_h.",
                symbol="n",
                required=False,
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "stiffener_torsion",
                "Free torsion constant J_sy or J_sx of a stiffener.",
                unit="mm**4",
                symbol="J_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "stiffener_section",
                "Stiffener section, for the clamping factor χ: open (1.0) or closed (1.23).",
                kind="choice",
                choices=("open", "closed"),
                default="open",
                default_reason="χ = 1.0, the lower value",
            ),
            Param(
                "panel_stress_gradient",
                "β_σ of a sub-panel between vertical stiffeners under in-plane bending: difference of the edge "
                "stresses over the larger compression.",
                symbol="β_σ",
                default=0.0,
                default_reason="uniform compression gives the lowest k_bpan",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "service_shear_stress",
                "Shear stress under the characteristic combination, checked against φ_s·f_v when post-buckling "
                "strength is used.",
                unit="MPa",
                symbol="τ_k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gravity_stress",
                "Vertical compressive stress in the plate from gravity load.",
                unit="MPa",
                symbol="σ_G",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "column_axial_sum",
                "Sum of the gravity axial forces in the boundary columns, to find σ_G by (B.2.7).",
                unit="kN",
                symbol="ΣN_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "column_area_sum",
                "Sum of the boundary column areas (concrete of filled tubes converted to steel).",
                unit="mm**2",
                symbol="ΣA_i",
                required=False,
                **_POS,
            ),
            Param(
                "bending_stress",
                "Bending stress in the plate from in-plane moment.",
                unit="MPa",
                symbol="σ_b",
                default=0.0,
                default_reason="no in-plane bending unless entered",
                hard_min=0.0,
            ),
            Param(
                "stiffener_spacing",
                "Stiffener spacing: a_x of vertical stiffeners (with post-buckling strength, or the clear width for "
                "closed stiffeners), or a_y of horizontal stiffeners. Stiffened panels default to equal spacing.",
                unit="mm",
                symbol="a_x",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_inertia",
                "Second moment of area I_sy or I_sx of a stiffener.",
                unit="mm**4",
                symbol="I_sy",
                required=False,
                **_POS,
            ),
            Param(
                "horizontal_stiffener_count",
                "Number of horizontal stiffeners n_h of a panel stiffened both ways.",
                symbol="n_h",
                required=False,
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "horizontal_stiffener_inertia",
                "Second moment of area I_sx of a horizontal stiffener, with 15t of plate each side (B.5.1).",
                unit="mm**4",
                symbol="I_sx",
                required=False,
                **_POS,
            ),
            Param(
                "horizontal_stiffener_torsion",
                "Free torsion constant J_sx of a horizontal stiffener.",
                unit="mm**4",
                symbol="J_sx",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "horizontal_stiffener_spacing",
                "Spacing a_y of the horizontal stiffeners of a panel stiffened both ways; defaults to h_s/(n_h + 1).",
                unit="mm",
                symbol="a_y",
                required=False,
                **_POS,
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
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="the value given in B.2.1",
                hard_min=0.0,
                hard_max=0.49,
            ),
        ),  # fmt: skip
        outputs=(
            Output("shear_ratio", "τ over the shear resistance.", "1"),
            Output("shear_resistance", "φ_s·f_v, or φ_sp·f_v with post-buckling strength.", "MPa", "τ_Rd"),
            Output("service_shear_ratio", "τ_k/(φ_s·f_v).", "1"),
            Output("beam_compression", "N = (φ_sp − φ_s)·a_s·t·f_v in the boundary beam.", "kN", "N"),
            Output("tension_field_load", "q_s = (φ_sp − φ_s)·t·f_v on the boundary beam.", "N/mm", "q_s"),
            Output("stiffener_force", "(φ_sp − φ_s)·a_x·t·f_v for a vertical stiffener.", "kN", "N_st"),
            Output("stiffener_rigidity", "γ = E·I_sy/(D·a_x).", "1", "γ"),
            Output("shear_threshold_rigidity", "γ_τth or γ_τth,h.", "1", "γ_τth"),
            Output("compression_threshold_rigidity", "γ_σth (vertical) or γ_x0 (horizontal).", "1", "γ_σth"),
            Output("gravity_stress", "σ_G used.", "MPa", "σ_G"),
            Output("gravity_ratio", "σ_G/(0.3·φ_σ·f).", "1"),
            Output("bending_ratio", "σ_b/(φ_bs·f).", "1"),
            Output("interaction", "(τ/φ_s·f_v)² + (σ_b/φ_bs·f)² + σ_G/(φ_σ·f).", "1"),
            Output("shear_stability_factor", "φ_s.", "1", "φ_s", intermediate=True),
            Output("post_buckling_factor", "φ_sp.", "1", "φ_sp", intermediate=True),
            Output("shear_slenderness", "λ_s.", "1", "λ_s", intermediate=True),
            Output(
                "elastic_shear_buckling_stress",
                "τ_cr0, or τ_cr of a stiffened panel.",
                "MPa",
                "τ_cr",
                intermediate=True,
            ),
            Output(
                "elastic_compression_buckling_stress",
                "σ_cr0, or σ_cr of a stiffened panel.",
                "MPa",
                "σ_cr",
                intermediate=True,
            ),
            Output(
                "elastic_bending_buckling_stress",
                "σ_bcr0, or σ_bcr of a stiffened panel.",
                "MPa",
                "σ_bcr",
                intermediate=True,
            ),
            Output("panel_shear_coefficient", "k_τp of a sub-panel.", "1", "k_τp", intermediate=True),
            Output("panel_spacing", "a_x or a_y used.", "mm", "a_x", intermediate=True),
            Output("torsion_factor", "η_v or η_h.", "1", "η", intermediate=True),
            Output("horizontal_stiffener_rigidity", "γ_x = E·I_sx/(D·a_y) (B.5.2-1).", "1", "γ_x"),
            Output("vertical_rigidity_limit", "40η_v (B.5.2-2).", "1", "γ_y,lim", intermediate=True),
            Output("horizontal_rigidity_limit", "33η_h (B.5.2-1).", "1", "γ_x,lim", intermediate=True),
            Output("rigid_stiffeners", "1 when both rigidity limits of B.5.2 are met, else 0.", "1"),
            Output("average_rigidity", "γ_av = √(γ_x·γ_y) (B.5.3-2).", "1", "γ_av", intermediate=True),
            Output("horizontal_torsion_factor", "η_h of the horizontal stiffeners.", "1", "η_h", intermediate=True),
            Output("horizontal_panel_spacing", "a_y used.", "mm", "a_y", intermediate=True),
            Output("subpanel_slenderness", "(a_x + a_y)/t (B.5.1).", "1", "(a_x+a_y)/t", intermediate=True),
            Output(
                "subpanel_shear_buckling_stress",
                "τ_crp of a sub-panel a_x by a_y (B.2.1 form).",
                "MPa",
                "τ_crp",
                intermediate=True,
            ),
            Output(
                "subpanel_compression_buckling_stress",
                "σ_crp of a sub-panel a_x by a_y (B.2.3 form).",
                "MPa",
                "σ_crp",
                intermediate=True,
            ),
            Output(
                "orthotropic_compression_buckling_stress",
                "σ_ycr of (B.5.4).",
                "MPa",
                "σ_ycr",
                intermediate=True,
            ),
            Output(
                "orthotropic_bending_buckling_stress",
                "σ_bcr of (B.5.5).",
                "MPa",
                "σ_bcr,o",
                intermediate=True,
            ),
            Output("shear_buckling_coefficient", "k_ss0.", "1", "k_ss0", intermediate=True),
            Output("compression_stability_factor", "φ_σ.", "1", "φ_σ", intermediate=True),
            Output("compression_buckling_coefficient", "k_σ0.", "1", "k_σ0", intermediate=True),
            Output("bending_stability_factor", "φ_bs.", "1", "φ_bs", intermediate=True),
            Output("bending_buckling_coefficient", "k_b0.", "1", "k_b0", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "τ_cr0 = k_ss0·π²E/(12(1 − ν²))·(t/a_s)²,   λ_s = √(f_y/(√3·τ_cr0))",
            "k_ss0 = 6.5 + 5/(h_s/a_s)² (h_s ≥ a_s),   5 + 6.5/(h_s/a_s)² (h_s ≤ a_s)",
            "φ_s = 1/∛(0.738 + λ_s⁶) ≤ 1,   φ_sp = 1/∛(0.552 + λ_s^3.6) ≤ 1",
            "τ ≤ φ_s·f_v  or  τ ≤ φ_sp·f_v",
            "N = (φ_sp − φ_s)·a_s·t·f_v,   q_s = (φ_sp − φ_s)·t·f_v",
            "γ = E·I_sy/(D·a_x) ≥ 60,   D = Et³/(12(1 − ν²))",
            "σ_G ≤ 0.3·φ_σ·f,   φ_σ = 1/(1 + λ_σ^2.4)^0.833,   k_σ0 = 1.23·(a_s/h_s + h_s/a_s)²",
            "σ_b ≤ φ_bs·f,   k_b0 = 11h_s²/a_s² + 14 + 2.2a_s²/h_s²",
            "(τ/(φ_s·f_v))² + (σ_b/(φ_bs·f))² + σ_G/(φ_σ·f) ≤ 1",
            "B.3: γ = E·I_sy/(D·a_x),   k_τp = χ[5.34 + 4/(h_s/a_x)²] or χ[4 + 5.34/(h_s/a_x)²]",
            "τ_cr = k_τp·π²E/(12(1 − ν²))·(t/a_x)²  (γ ≥ γ_τth)",
            "γ < γ_τth: k_ss = k_ss0·a_x²/a_s² + (k_τp − k_ss0·a_x²/a_s²)·(γ/γ_τth)^0.6",
            "γ_τth = 6η_v(7β² − 5) ≥ 6,   η_v = 0.42 + 0.58/[1 + 5.42(J_sy/I_sy)^2.6]^0.77",
            "σ_cr = σ_cr0 + (σ_crp − σ_cr0)·γ/γ_σth,   k_pan = 4χ,   k_bpan = 4 + 2β_σ + 2β_σ³",
            "γ_σth = 1.5(1 + 1/n_v)[k_pan(n_v + 1)² − k_σ0]·h_s²/a_s²",
            "B.4: γ_x = E·I_sx/(D·a_y),   k_ss = k_ss0 + (k_τp − k_ss0)(γ_x/γ_τth,h)^0.6",
            "γ_τth,h = 6η_h(7β_h² − 4) ≥ 5,   β_h = a_s/a_y",
            "k_pan = (a_s/a_y + a_y/a_s)²,   K_bpan = 11(a_y/a_s)² + 14 + 2.2(a_s/a_y)²",
            "σ_cr = σ_cr0 + (σ_crp − σ_cr0)(γ_x/γ_x0)^0.6",
            "γ_x0 = 0.3(1 + cos(π/(n_h + 1)))(1 + a_s²/a_y²)²",
            "B.5: (a_x + a_y)/t ≤ 220 (open) or 250 (closed)",
            "γ_x = E·I_sx/(D·a_y) ≥ 33η_h,   γ_y = E·I_sy/(D·a_x) ≥ 40η_v",
            "τ_cr = τ_cr0 + (τ_crp − τ_cr0)[γ_av/(36.33√(η_v·η_h))]^0.7 ≤ τ_crp",
            "γ_av = √(γ_x·γ_y)",
            "σ_ycr = π²/(a_s²t)·(h_s²D_x/a_s² + 2D_xy + D_y·a_s²/h_s²)",
            "σ_ycr = 2π²/(a_s²t)·(√(D_x·D_y) + D_xy)  (h_s/a_s ≥ (D_y/D_x)^0.25)",
            "D_x = D + E·I_sx/a_y,   D_y = D + E·I_sy/a_x",
            "D_xy = D + ½(G·J_sx/a_x + G·J_sy/a_y)",
            "σ_bcr = 6π²/(a_s²t)·(a_s²D_y/h_s² + 2D_xy + D_x·h_s²/a_s²)",
            "σ_bcr = 12π²/(a_s²t)·(√(D_x·D_y) + D_xy)  (h_s/a_s ≥ ⅔(D_y/D_x)^0.25)",
        ),
        assumptions=(
            "λ_σ and λ_b are √(f_y/σ_cr0) and √(f_y/σ_bcr0), with the elastic buckling stresses in the same plate "
            "form as τ_cr0.",
            "The interaction (B.2.5) is reported when a gravity or bending stress is entered.",
            "The stiffener force (φ_sp − φ_s)·a_x·t·f_v is read as the axial strength each vertical stiffener needs.",
            '"γ_τth ≥ 6" and "≥ 5" in (B.3.2-6) and (B.4.1-4) are read as lower bounds on the threshold.',
            "For vertical stiffeners the bending buckling stress uses the same interpolation with γ_σth as the "
            "compression buckling stress (B.3.4).",
            "B.5: the sub-panel critical stresses τ_crp and σ_crp use the B.2.1 and B.2.3 forms with a_x and a_y "
            "in place of a_s and h_s.",
            "B.5: when both rigidity limits of B.5.2 are met, τ_cr = τ_crp and σ_cr = σ_crp (sub-panel check only).",
            "B.5: σ_cr from (B.5.4) and σ_bcr from (B.5.5) are capped at the sub-panel σ_crp, so that local "
            "buckling between the stiffeners is not missed.",
            "B.5: D_xy follows the printed (B.5.4-5), G·J_sx/a_x + G·J_sy/a_y, with G = E/(2(1 + ν)) and the plate "
            "thickness t as t_s.",
        ),
        limitations=(
            "Openings (B.2.6, B.5.7) are not covered.",
            "Stiffened panels are checked without post-buckling strength (B.3.1).",
            "The AISC 341 special plate shear wall is not covered here; see mechanical/G-7730.",
            "The boundary beams and columns themselves are not checked.",
        ),
        sources=(JGJ_99,),
        related=("mechanical/G-5101", "mechanical/G-8507"),
        formula=_formula,
    )
)
