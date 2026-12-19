"""mechanical/G-8408 — resistance of steel members in fire, uniform temperature: EN 1993-1-2 4.2.3.1 to 4.2.3.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8405_steel_fire_retention_factors import factors

CALC_ID = "mechanical/G-8408"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_GAMMA = {"hard_min": 1.0, "default": 1.0}

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="2.3 (γ_M,fi), 4.2.3.1 (4.3), 4.2.3.2 (4.5) to (4.7), 4.2.3.3 (4.8), (4.10) to (4.15), (7), (8), "
    "4.2.3.4 (4.17) to (4.19), table 3.1",
    note="Tension: N_fi,θ,Rd = k_y,θ·N_Rd·γ_M0/γ_M,fi. Compression (class 1 to 3): N_b,fi,t,Rd = χ_fi·A·k_y,θ·f_y/"
    "γ_M,fi, χ_fi = 1/(φ_θ + √(φ_θ² − λ̄_θ²)), φ_θ = ½(1 + αλ̄_θ + λ̄_θ²), α = 0.65√(235/f_y), λ̄_θ = λ̄[k_y,θ/"
    "k_E,θ]^0.5, χ_fi the lesser of χ_y,fi and χ_z,fi. Bending: M_fi,t,Rd = k_y,θ·M_Rd·(γ_M0/γ_M,fi)/(κ_1κ_2) ≤ M_Rd, "
    "M_Rd = M_pl,Rd (class 1, 2) or M_el,Rd (class 3); κ_1 = 1.0 four sides, 0.70 unprotected three sides with slab, "
    "0.85 protected three sides with slab; κ_2 = 0.85 at supports of statically indeterminate beams, else 1.0. "
    "Lateral-torsional buckling: M_b,fi,t,Rd = χ_LT,fi·W_y·k_y,θ,com·f_y/γ_M,fi with χ_LT,fi from (4.12) to (4.15) "
    "using λ̄_LT,θ,com = λ̄_LT[k_y,θ,com/k_E,θ,com]^0.5. γ_M,fi = 1.0 recommended. Method cited; text not "
    "reproduced. Checked against the public copy on 2026-12-19.",
)
EC3 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1.3 (6.50)",
    note="λ̄ = (L_cr/i)/λ_1 with λ_1 = π√(E/f_y), for class 1, 2 and 3 cross-sections; here with L_cr = l_fi.",
)
KAPPA1 = {"four_sides": 1.0, "three_sides_unprotected": 0.70, "three_sides_protected": 0.85}


def chi_fi(lam, fy):
    """Reduction factor (4.6) / (4.12) for a non-dimensional slenderness at temperature."""
    alpha = 0.65 * math.sqrt(235.0 / fy)
    phi = 0.5 * (1.0 + alpha * lam + lam * lam)
    return min(1.0, 1.0 / (phi + math.sqrt(phi * phi - lam * lam)))


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="See EN 1993-1-2 4.2.3.",
        )


def _k(t):
    if t > 1200.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {t:g} °C is above 1200 °C, the end of table 3.1. No result is returned.",
            hint="All factors are zero at 1200 °C.",
        )
    ke, _kp, ky = factors("en_1993_1_2", t)
    if ky <= 0.0 or ke <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {t:g} °C the steel has no strength or stiffness left. No result is returned.",
            hint="Table 3.1 ends at zero at 1200 °C.",
        )
    return ke, ky


def _formula(v, ctx):
    fy, e, gfi, g0 = v["yield_strength"], v["elastic_modulus"], v["gamma_m_fi"], v["gamma_m0"]
    ke, ky = _k(v["temperature"])
    out = {"yield_factor": ky, "modulus_factor": ke}
    member = v["member"]
    if member == "tension":
        _need(v, ["area"], "tension")
        nrd = v["area"] * fy / g0 / 1000.0
        out["normal_resistance"] = nrd
        out["fire_resistance"] = ky * nrd * g0 / gfi
    elif member == "compression":
        _need(v, ["area", "buckling_length_y", "radius_y"], "compression")
        lam1 = math.pi * math.sqrt(e / fy)
        chis = []
        for length, radius, name in (
            (v["buckling_length_y"], v["radius_y"], "y"),
            (v["buckling_length_z"], v["radius_z"], "z"),
        ):
            if length is None and radius is None:
                continue
            if length is None or radius is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: give both l_fi,{name} and i_{name}. No result is returned.",
                    hint="Each buckling axis needs its buckling length and radius of gyration.",
                )
            lam = length * 1000.0 / radius / lam1
            lam_t = lam * math.sqrt(ky / ke)
            chi = chi_fi(lam_t, fy)
            out[f"slenderness_{name}"] = lam_t
            out[f"chi_{name}"] = chi
            chis.append(chi)
        out["chi_fi"] = min(chis)
        out["fire_resistance"] = out["chi_fi"] * v["area"] * ky * fy / gfi / 1000.0
    elif member == "bending":
        _need(v, ["section_modulus"], "bending")
        mrd = v["section_modulus"] * fy / g0 / 1e6
        k12 = KAPPA1[v["exposure"]] * (0.85 if v["indeterminate_support"] else 1.0)
        out["normal_moment"] = mrd
        out["adaptation_product"] = k12
        m = ky * mrd * (g0 / gfi) / k12
        if m > mrd:
            ctx.warn("capped_at_mrd", "k_y,θ·M_Rd/(κ_1κ_2) exceeds M_Rd; the resistance is capped at M_Rd.")
            m = mrd
        out["fire_moment"] = m
    else:
        _need(v, ["section_modulus", "lt_slenderness"], "lateral-torsional buckling")
        t_com = v["compression_flange_temperature"]
        if t_com is None:
            ke_c, ky_c = ke, ky
        else:
            ke_c, ky_c = _k(t_com)
        lam_t = v["lt_slenderness"] * math.sqrt(ky_c / ke_c)
        chi = chi_fi(lam_t, fy)
        out["lt_slenderness_fire"] = lam_t
        out["chi_lt_fi"] = chi
        out["fire_moment"] = chi * v["section_modulus"] * ky_c * fy / gfi / 1e6
    if member in ("tension", "compression") and v["fire_design_force"] is not None:
        out["utilization"] = v["fire_design_force"] / out["fire_resistance"]
    elif member in ("bending", "lateral_torsional") and v["fire_design_moment"] is not None:
        out["utilization"] = v["fire_design_moment"] / out["fire_moment"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel member resistance in fire, uniform temperature: tension, buckling, bending, LTB (EN 1993-1-2 4.2.3)",
        version="1.0.0",
        summary=(
            "Design resistance of a class 1, 2 or 3 steel member at a uniform temperature θ_a to EN 1993-1-2 4.2.3: "
            "tension (4.3), flexural buckling with χ_fi and λ̄_θ (4.5) to (4.7), bending with the adaptation factors "
            "κ_1, κ_2 (4.8), (4.10), (4.17), and lateral-torsional buckling with χ_LT,fi (4.11) to (4.15)."
        ),
        keywords=(
            "EN 1993-1-2 4.2.3",
            "fire resistance of steel column chi fi",
            "buckling resistance in fire",
            "moment resistance in fire kappa1 kappa2",
            "lateral torsional buckling fire",
            "欧标",
            "火灾",
            "高温下构件抗力",
            "火灾下稳定系数",
        ),
        inputs=(
            Param(
                "member",
                "tension, compression, bending (cross-section) or lateral_torsional.",
                kind="choice",
                choices=("tension", "compression", "bending", "lateral_torsional"),
            ),
            Param("temperature", "Uniform steel temperature θ_a.", unit="degC", symbol="θ_a", hard_min=20.0),
            Param("yield_strength", "Yield strength f_y at 20 °C.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E at 20 °C.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="210,000 MPa, EN 1993-1-1 3.2.6",
                **_POS,
            ),
            Param(
                "area", "Cross-section area A (tension, compression).", unit="mm**2", symbol="A", required=False, **_POS
            ),
            Param(
                "buckling_length_y",
                "Buckling length in fire l_fi,y.",
                unit="m",
                symbol="l_fi,y",
                required=False,
                **_POS,
            ),
            Param("radius_y", "Radius of gyration i_y.", unit="mm", symbol="i_y", required=False, **_POS),
            Param(
                "buckling_length_z",
                "Buckling length in fire l_fi,z.",
                unit="m",
                symbol="l_fi,z",
                required=False,
                **_POS,
            ),
            Param("radius_z", "Radius of gyration i_z.", unit="mm", symbol="i_z", required=False, **_POS),
            Param(
                "section_modulus",
                "W_pl,y for class 1 and 2, W_el,y for class 3 (bending, lateral_torsional).",
                unit="mm**3",
                symbol="W_y",
                required=False,
                **_POS,
            ),
            Param(
                "exposure",
                "Exposure for κ_1 (bending): four_sides, three_sides_unprotected or three_sides_protected (slab on top).",
                kind="choice",
                choices=("four_sides", "three_sides_unprotected", "three_sides_protected"),
                default="four_sides",
                default_reason="κ_1 = 1.0, beam exposed on all four sides",
            ),
            Param(
                "indeterminate_support",
                "1 at the supports of a statically indeterminate beam (κ_2 = 0.85), 0 otherwise (bending).",
                symbol="κ_2 case",
                whole=True,
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="κ_2 = 1.0, all other cases",
            ),
            Param(
                "lt_slenderness",
                "λ̄_LT at normal temperature, from EN 1993-1-1 6.3.2 (lateral_torsional).",
                symbol="λ̄_LT",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "compression_flange_temperature",
                "θ_a,com, maximum temperature of the compression flange (lateral_torsional); θ_a if not given.",
                unit="degC",
                symbol="θ_a,com",
                required=False,
                hard_min=20.0,
            ),
            Param(
                "gamma_m0",
                "γ_M0.",
                symbol="γ_M0",
                default_reason="recommended value in EN 1993-1-1 6.1 NOTE 2B",
                **_GAMMA,
            ),
            Param(
                "gamma_m_fi",
                "γ_M,fi.",
                symbol="γ_M,fi",
                default_reason="recommended value in EN 1993-1-2 2.3",
                **_GAMMA,
            ),
            Param(
                "fire_design_force",
                "E_fi,d, axial force in fire (tension, compression).",
                unit="kN",
                symbol="N_fi,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "fire_design_moment",
                "E_fi,d, bending moment in fire (bending, lateral_torsional).",
                unit="kN*m",
                symbol="M_fi,Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("fire_resistance", "N_fi,θ,Rd (tension) or N_b,fi,t,Rd (compression).", "kN", "N_fi,Rd"),
            Output("fire_moment", "M_fi,t,Rd (bending) or M_b,fi,t,Rd (lateral_torsional).", "kN*m", "M_fi,Rd"),
            Output("utilization", "E_fi,d over the resistance in fire.", "1", "μ"),
            Output("yield_factor", "k_y,θ.", "1", "k_y,θ", intermediate=True),
            Output("modulus_factor", "k_E,θ.", "1", "k_E,θ", intermediate=True),
            Output("normal_resistance", "N_Rd = A·f_y/γ_M0.", "kN", "N_Rd", intermediate=True),
            Output("normal_moment", "M_Rd = W_y·f_y/γ_M0.", "kN*m", "M_Rd", intermediate=True),
            Output("adaptation_product", "κ_1κ_2.", "1", "κ_1κ_2", intermediate=True),
            Output("slenderness_y", "λ̄_θ about y.", "1", "λ̄_θ,y", intermediate=True),
            Output("slenderness_z", "λ̄_θ about z.", "1", "λ̄_θ,z", intermediate=True),
            Output("chi_y", "χ_y,fi.", "1", "χ_y,fi", intermediate=True),
            Output("chi_z", "χ_z,fi.", "1", "χ_z,fi", intermediate=True),
            Output("chi_fi", "χ_fi, the lesser of χ_y,fi and χ_z,fi.", "1", "χ_fi", intermediate=True),
            Output("lt_slenderness_fire", "λ̄_LT,θ,com.", "1", "λ̄_LT,θ,com", intermediate=True),
            Output("chi_lt_fi", "χ_LT,fi.", "1", "χ_LT,fi", intermediate=True),
        ),
        formulas=(
            "N_fi,θ,Rd = k_y,θ·N_Rd·γ_M0/γ_M,fi",
            "N_b,fi,t,Rd = χ_fi·A·k_y,θ·f_y/γ_M,fi",
            "χ_fi = 1/(φ_θ + √(φ_θ² − λ̄_θ²)),   φ_θ = ½(1 + αλ̄_θ + λ̄_θ²),   α = 0.65√(235/f_y)",
            "λ̄_θ = λ̄·√(k_y,θ/k_E,θ),   λ̄ = (l_fi/i)/(π√(E/f_y))",
            "M_fi,t,Rd = k_y,θ·M_Rd·(γ_M0/γ_M,fi)/(κ_1κ_2) ≤ M_Rd",
            "M_b,fi,t,Rd = χ_LT,fi·W_y·k_y,θ,com·f_y/γ_M,fi,   λ̄_LT,θ,com = λ̄_LT·√(k_y,θ,com/k_E,θ,com)",
        ),
        assumptions=(
            "Uniform temperature over the member at time t (κ_1, κ_2 adapt the bending resistance for non-uniform "
            "temperature as 4.2.3.3 (3) allows).",
            "The section class is checked by the user with ε = 0.85√(235/f_y) (4.2.2); W_y is W_pl,y for class 1 and "
            "2, W_el,y for class 3.",
            "χ_fi and χ_LT,fi are capped at 1.0.",
        ),
        limitations=(
            "Class 4 sections (4.2.3.6), combined bending and axial compression (4.2.3.5), shear (4.16) and "
            "non-uniform temperature by elemental areas (4.4), (4.9) are not covered.",
            "Buckling lengths in fire, λ̄_LT and the steel temperatures are inputs.",
        ),
        sources=(EN, EC3),
        related=("mechanical/G-8405", "mechanical/G-8407", "mechanical/G-8410"),
        formula=_formula,
    )
)
