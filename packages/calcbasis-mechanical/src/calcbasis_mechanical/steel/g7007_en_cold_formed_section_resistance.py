"""mechanical/G-7007 — cross-section resistances of cold-formed members, EN 1993-1-3 6.1.2 to 6.1.6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7007"
CHECKS = ("tension", "compression", "bending", "shear", "torsion")
ELEMENTS = ("internal", "outstand", "stiffened")
YES_NO = ("no", "yes")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.1.2 to 6.1.6, expressions (6.1) to (6.11c) and table 6.1; 2(3) for γM0 (2006 edition with AC:2009)",
    note="N_t,Rd = f_ya·A_g/γM0 ≤ F_n,Rd (6.1). N_c,Rd = A_eff·f_yb/γM0 when A_eff < A_g (6.2), otherwise "
    "A_g·(f_yb + (f_ya − f_yb)·4(1 − λ̄_e/λ̄_e0))/γM0 ≤ A_g·f_ya/γM0 (6.3), with λ̄_e0 = 0.673 for plane elements "
    "and 0.65 for stiffened elements. M_c,Rd = W_eff·f_yb/γM0 when W_eff < W_el (6.4), otherwise "
    "f_yb·(W_el + (W_pl − W_el)·4(1 − λ̄_e,max/λ̄_e0))/γM0 ≤ W_pl·f_yb/γM0 (6.5), with λ̄_e0 = "
    "0.5 + √(0.25 − 0.055(3 + ψ)) for internal and 0.673 for outstand elements; (6.5) only for bending about "
    "one principal axis, no torsional, flexural-torsional, lateral-torsional or distortional buckling and web "
    "angle φ > 60°, otherwise M_c,Rd = W_el·f_ya/γM0 (6.6). V_b,Rd = (h_w/sin φ)·t·f_bv/γM0 (6.8) with f_bv "
    "from table 6.1 and λ̄_w = 0.346·(s_w/t)·√(f_yb/E) (6.10a) or, with longitudinal web stiffeners, "
    "0.346·(s_d/t)·√(5.34·f_yb/(k_τ·E)) ≥ 0.346·(s_p/t)·√(f_yb/E), k_τ = 5.34 + 2.10/t·(ΣI_s/s_d)^(1/3) "
    "(6.10b). Torsion: σ_tot ≤ f_ya/γM0, τ_tot ≤ f_ya/(√3·γM0), √(σ_tot² + 3τ_tot²) ≤ 1.1·f_ya/γM0 "
    "(6.11a to c). Recommended γM0 = 1.00. Method cited; text not reproduced. Checked against a public copy of "
    "EN 1993-1-3:2006 (PDF pages 10, 44 to 49) on 2026-12-20.",
)


def internal_limit(psi: float) -> float:
    """λ̄_e0 of a doubly supported plane element for bending, 6.1.4.1(1)."""
    return 0.5 + math.sqrt(0.25 - 0.055 * (3.0 + psi))


def shear_strength(fyb: float, slenderness: float, stiffened_support: bool) -> float:
    """f_bv by table 6.1."""
    if slenderness <= 0.83:
        return 0.58 * fyb
    if slenderness < 1.40 or stiffened_support:
        return 0.48 * fyb / slenderness
    return 0.67 * fyb / slenderness**2


def _need(v, names, check):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"The {check} check needs {', '.join(missing)}.",
            hint="Give the listed inputs, or choose another check.",
        )


def _limit(v, check):
    element = v["element"]
    if element is None:
        raise CalcError("missing_input", f"The {check} check needs element.", hint="Choose the decisive element.")
    if element == "outstand":
        return 0.673
    if element == "stiffened":
        if check == "bending":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: (6.5) gives λ̄_e0 for plane elements only. "
                "No result is returned.",
                hint="Use internal or outstand for the decisive plane element.",
            )
        return 0.65
    if check == "compression":
        return 0.673
    if v["stress_ratio"] is None:
        raise CalcError(
            "missing_input",
            "The bending check of an internal element needs stress_ratio ψ.",
            hint="ψ = σ2/σ1 of the decisive element; −1 for a web in pure bending.",
        )
    return internal_limit(v["stress_ratio"])


def _formula(v, ctx):
    check = v["check"]
    if check not in CHECKS:
        raise CalcError("invalid_value", f"check = {check!r} is not one of {', '.join(CHECKS)}.", hint="Pick one.")
    fyb, g0 = v["basic_yield_strength"], v["gamma_m0"]
    fya = v["average_yield_strength"] if v["average_yield_strength"] is not None else fyb
    if fya < fyb:
        raise CalcError(
            "invalid_value",
            "The average yield strength f_ya cannot be below the basic yield strength f_yb.",
            hint="Use G-7002 for f_ya, or leave it out to use f_yb.",
        )
    out: dict[str, float] = {"design_yield_strength": fya}
    if check == "tension":
        _need(v, ("gross_area",), check)
        nt = fya * v["gross_area"] / g0 / 1000.0
        out["gross_section_resistance"] = nt
        if v["net_section_resistance"] is not None and v["net_section_resistance"] < nt:
            nt = v["net_section_resistance"]
            ctx.warn("net_section_governs", "The net-section resistance F_n,Rd at the fasteners governs (6.1).")
        out["tension_resistance"] = nt
    elif check == "compression":
        _need(v, ("gross_area", "effective_area"), check)
        ag, aeff = v["gross_area"], v["effective_area"]
        if aeff > ag:
            raise CalcError("invalid_value", "A_eff cannot exceed A_g.", hint="Check the effective area.")
        if aeff < ag:
            out["compression_resistance"] = aeff * fyb / g0 / 1000.0
            out["design_yield_strength"] = fyb
        else:
            _need(v, ("element_slenderness",), check)
            lim = _limit(v, check)
            stress = fyb + (fya - fyb) * 4.0 * (1.0 - v["element_slenderness"] / lim)
            out["limiting_slenderness"] = lim
            out["design_yield_strength"] = min(stress, fya)
            out["compression_resistance"] = ag * min(stress, fya) / g0 / 1000.0
            if v["element_slenderness"] > lim:
                ctx.warn(
                    "slender_but_fully_effective",
                    "λ̄_e is above λ̄_e0 although A_eff = A_g; (6.3) then gives less than f_yb. Check A_eff.",
                )
    elif check == "bending":
        _need(v, ("elastic_modulus", "effective_modulus"), check)
        wel, weff = v["elastic_modulus"], v["effective_modulus"]
        if weff > wel:
            raise CalcError("invalid_value", "W_eff cannot exceed W_el.", hint="Check the effective modulus.")
        if weff < wel:
            out["moment_resistance"] = weff * fyb / g0 / 1e6
            out["design_yield_strength"] = fyb
        elif v["plastic_reserve"] == "yes":
            _need(v, ("plastic_modulus", "element_slenderness"), check)
            wpl = v["plastic_modulus"]
            if wpl < wel:
                raise CalcError("invalid_value", "W_pl cannot be below W_el.", hint="Check the plastic modulus.")
            lim = _limit(v, check)
            m = fyb * (wel + (wpl - wel) * 4.0 * (1.0 - v["element_slenderness"] / lim)) / g0
            out["limiting_slenderness"] = lim
            out["moment_resistance"] = min(m, wpl * fyb / g0) / 1e6
            out["design_yield_strength"] = fyb
        else:
            out["moment_resistance"] = wel * fya / g0 / 1e6
            ctx.warn(
                "elastic_only",
                "The conditions of 6.1.4.1(2) are not confirmed, so (6.6) M_c,Rd = W_el·f_ya/γM0 is used.",
            )
    elif check == "shear":
        _need(v, ("web_height", "thickness", "web_slant_height"), check)
        t, phi = v["thickness"], v["web_angle"]
        e = v["elastic_modulus_e"]
        if v["stiffened_web_depth"] is None:
            lam = 0.346 * v["web_slant_height"] / t * math.sqrt(fyb / e)
        else:
            _need(v, ("largest_plane_height", "stiffener_inertia"), check)
            sd = v["stiffened_web_depth"]
            ktau = 5.34 + 2.10 / t * (v["stiffener_inertia"] / sd) ** (1.0 / 3.0)
            lam = max(
                0.346 * sd / t * math.sqrt(5.34 * fyb / (ktau * e)),
                0.346 * v["largest_plane_height"] / t * math.sqrt(fyb / e),
            )
            out["shear_buckling_coefficient"] = ktau
        fbv = shear_strength(fyb, lam, v["support_stiffening"] == "yes")
        out["web_slenderness"] = lam
        out["shear_buckling_strength"] = fbv
        out["shear_resistance"] = v["web_height"] / math.sin(math.radians(phi)) * t * fbv / g0 / 1000.0
    else:
        _need(v, ("direct_stress", "shear_stress"), check)
        s, tau = abs(v["direct_stress"]), abs(v["shear_stress"])
        f = fya / g0
        out["direct_stress_ratio"] = s / f
        out["shear_stress_ratio"] = tau / (f / math.sqrt(3.0))
        out["combined_stress_ratio"] = math.sqrt(s**2 + 3.0 * tau**2) / (1.1 * f)
        out["utilization"] = max(out["direct_stress_ratio"], out["shear_stress_ratio"], out["combined_stress_ratio"])
        if out["utilization"] > 1.0:
            ctx.warn("torsion_check_fails", "One of (6.11a) to (6.11c) is not satisfied.")
    return out


def _q(name, desc, unit, symbol, **kw):
    return Param(name, desc, unit=unit, symbol=symbol, required=False, **_POS, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section resistance of cold-formed members (EN 1993-1-3 6.1.2 to 6.1.6)",
        version="1.0.0",
        summary=(
            "Design resistances of a cold-formed steel cross-section by EN 1993-1-3: tension (6.1), compression "
            "with the cold-working bonus of (6.3) when the section is fully effective, bending with the "
            "elastic-plastic reserve of (6.5), web shear with the shear buckling strength of table 6.1, and the "
            "stress checks for torsion (6.11a to c). Effective properties come from the user."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "cold formed steel",
            "cross-section resistance",
            "tension resistance",
            "compression resistance",
            "moment resistance",
            "shear buckling strength",
            "fbv",
            "torsion",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "截面承载力",
            "抗剪屈曲强度",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "check",
                "tension (6.1), compression (6.2, 6.3), bending (6.4 to 6.6), shear (6.8, table 6.1) or "
                "torsion stress checks (6.11).",
                kind="choice",
                choices=CHECKS,
            ),
            Param(
                "basic_yield_strength",
                "Basic yield strength f_yb of the sheet.",
                unit="MPa",
                symbol="f_yb",
                soft_min=200.0,
                soft_max=550.0,
                range_reason="Steels for cold-formed members in EN 1993-1-3 table 3.1 run from about 220 to 550 MPa.",
                **_POS,
            ),
            _q(
                "average_yield_strength",
                "Average yield strength f_ya by 3.2.2 (G-7002). Leave out to use f_yb.",
                "MPa",
                "f_ya",
            ),
            Param(
                "gamma_m0",
                "Partial factor γM0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="value recommended in EN 1993-1-3 2(3)",
                hard_min=1.0,
                soft_max=1.25,
            ),
            _q("gross_area", "Gross area A_g (tension, compression).", "mm**2", "A_g"),
            _q(
                "net_section_resistance",
                "Net-section resistance F_n,Rd at the fasteners (tension, optional).",
                "kN",
                "F_n,Rd",
            ),
            _q("effective_area", "Effective area A_eff at uniform stress f_yb (compression).", "mm**2", "A_eff"),
            _q("elastic_modulus", "Gross elastic section modulus W_el (bending).", "mm**3", "W_el"),
            _q("effective_modulus", "Effective section modulus W_eff (bending).", "mm**3", "W_eff"),
            _q(
                "plastic_modulus", "Plastic section modulus W_pl (bending with plastic_reserve = yes).", "mm**3", "W_pl"
            ),
            _q(
                "element_slenderness",
                "λ̄_e of the decisive element: λ̄_p for plane, λ̄_d for stiffened elements "
                "(compression and bending with A_eff = A_g or W_eff = W_el).",
                "1",
                "λ̄_e",
            ),
            Param(
                "element",
                "Decisive element: internal (doubly supported plane), outstand, or stiffened (compression only).",
                kind="choice",
                choices=ELEMENTS,
                required=False,
            ),
            Param(
                "stress_ratio",
                "Stress ratio ψ of an internal element in bending.",
                symbol="ψ",
                required=False,
                hard_min=-3.0,
                hard_max=1.0,
            ),
            Param(
                "plastic_reserve",
                "yes when 6.1.4.1(2) holds: bending about one principal axis, no torsional, lateral-torsional or "
                "distortional buckling, web angle φ > 60°.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="(6.6) applies unless all the conditions of 6.1.4.1(2) are confirmed",
            ),
            _q("web_height", "Web height h_w between flange midlines (shear).", "mm", "h_w"),
            _q("thickness", "Design core thickness t (shear).", "mm", "t"),
            _q("web_slant_height", "Slant height s_w of the web between corner midpoints (shear).", "mm", "s_w"),
            Param(
                "web_angle",
                "Slope φ of the web relative to the flanges.",
                unit="deg",
                symbol="φ",
                default=90.0,
                default_reason="webs perpendicular to the flanges",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "support_stiffening",
                "yes when the web is stiffened at the support (cleats that prevent distortion and carry the reaction).",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="the lower f_bv for λ̄_w ≥ 1.40 is the safe side",
            ),
            _q(
                "stiffened_web_depth",
                "Total developed slant height s_d of a longitudinally stiffened web "
                "(6.10b). Leave out for a plain web.",
                "mm",
                "s_d",
            ),
            _q(
                "largest_plane_height",
                "Slant height s_p of the largest plane element of the stiffened web.",
                "mm",
                "s_p",
            ),
            _q("stiffener_inertia", "ΣI_s of the longitudinal web stiffeners about axis a–a.", "mm**4", "ΣI_s"),
            Param(
                "elastic_modulus_e",
                "Modulus of elasticity E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6 value for steel",
                **_POS,
            ),
            Param(
                "direct_stress",
                "Total direct stress σ_tot,Ed on the effective section (torsion).",
                unit="MPa",
                symbol="σ_tot,Ed",
                required=False,
            ),
            Param(
                "shear_stress",
                "Total shear stress τ_tot,Ed on the gross section (torsion).",
                unit="MPa",
                symbol="τ_tot,Ed",
                required=False,
            ),
        ),  # fmt: skip
        outputs=(
            Output("tension_resistance", "N_t,Rd.", "kN", "N_t,Rd"),
            Output("compression_resistance", "N_c,Rd.", "kN", "N_c,Rd"),
            Output("moment_resistance", "M_c,Rd.", "kN*m", "M_c,Rd"),
            Output("shear_resistance", "V_b,Rd.", "kN", "V_b,Rd"),
            Output("utilization", "Largest ratio of (6.11a) to (6.11c).", "1"),
            Output("design_yield_strength", "Stress used for the resistance.", "MPa", "f_y", intermediate=True),
            Output("gross_section_resistance", "f_ya·A_g/γM0.", "kN", intermediate=True),
            Output("limiting_slenderness", "λ̄_e0.", "1", "λ̄_e0", intermediate=True),
            Output("web_slenderness", "λ̄_w.", "1", "λ̄_w", intermediate=True),
            Output("shear_buckling_strength", "f_bv.", "MPa", "f_bv", intermediate=True),
            Output("shear_buckling_coefficient", "k_τ.", "1", "k_τ", intermediate=True),
            Output("direct_stress_ratio", "σ_tot,Ed/(f_ya/γM0).", "1", intermediate=True),
            Output("shear_stress_ratio", "τ_tot,Ed/(f_ya/(√3·γM0)).", "1", intermediate=True),
            Output("combined_stress_ratio", "√(σ² + 3τ²)/(1.1·f_ya/γM0).", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "N_t,Rd = f_ya·A_g/γM0 ≤ F_n,Rd   (6.1)",
            "N_c,Rd = A_eff·f_yb/γM0 if A_eff < A_g   (6.2)",
            "N_c,Rd = A_g·(f_yb + (f_ya − f_yb)·4(1 − λ̄_e/λ̄_e0))/γM0",
            "    ≤ A_g·f_ya/γM0 if A_eff = A_g   (6.3)",
            "M_c,Rd = W_eff·f_yb/γM0 if W_eff < W_el   (6.4)",
            "M_c,Rd = f_yb·(W_el + (W_pl − W_el)·4(1 − λ̄_e,max/λ̄_e0))/γM0",
            "    ≤ W_pl·f_yb/γM0   (6.5)",
            "M_c,Rd = W_el·f_ya/γM0 if 6.1.4.1(2) is not met   (6.6)",
            "λ̄_e0 = 0.5 + √(0.25 − 0.055(3 + ψ)) (internal), 0.673 (outstand)",
            "λ̄_e0 = 0.673 (plane), 0.65 (stiffened) for (6.3)",
            "V_b,Rd = (h_w/sin φ)·t·f_bv/γM0   (6.8)",
            "λ̄_w = 0.346·(s_w/t)·√(f_yb/E)   (6.10a)",
            "λ̄_w = 0.346·(s_d/t)·√(5.34·f_yb/(k_τ·E)) ≥ 0.346·(s_p/t)·√(f_yb/E)   (6.10b)",
            "k_τ = 5.34 + 2.10/t·(ΣI_s/s_d)^(1/3)",
            "f_bv = 0.58·f_yb (λ̄_w ≤ 0.83); 0.48·f_yb/λ̄_w (0.83 < λ̄_w < 1.40)",
            "f_bv = 0.67·f_yb/λ̄_w² (λ̄_w ≥ 1.40), or 0.48·f_yb/λ̄_w with support stiffening",
            "σ_tot ≤ f_ya/γM0; τ_tot ≤ f_ya/(√3·γM0)   (6.11a, b)",
            "√(σ_tot² + 3τ_tot²) ≤ 1.1·f_ya/γM0   (6.11c)",
        ),
        assumptions=(
            "A_eff, W_eff, λ̄_e and the stresses for torsion are worked out by the user (section 5.5, G-7006).",
            "f_ya is used only where the code allows it; f_yb otherwise.",
        ),
        limitations=(
            "Angles connected through one leg in tension are designed by EN 1993-1-8 3.10.3, not here.",
            "Shift e_N of the effective centroid under compression is handled in the interaction checks (6.1.9).",
            "Shear lag (6.1.4.3) and the tension-flange yielding case of 6.1.4.2 are not covered.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7002", "mechanical/G-7008", "mechanical/G-7009"),
        formula=_formula,
    )
)
