"""mechanical/G-5206 — EN 1993-1-5 resistance of a web to a transverse force (patch loading)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5206"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="6.1 to 6.6, figure 6.1 (2006 edition with corrigendum AC:2009)",
    note="F_Rd = f_yw·L_eff·t_w/γ_M1 with L_eff = χ_F·ℓ_y, χ_F = 0.5/λ_F ≤ 1.0, λ_F = √(ℓ_y·t_w·f_yw/F_cr), "
    "F_cr = 0.9·k_F·E·t_w³/h_w. k_F from figure 6.1 for the three types of load application; ℓ_y from expressions "
    "(6.8) to (6.13). Method cited; text not reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy "
    "with the corrigendum) on 2026-12-18.",
)


def buckling_coefficient(load_type: str, hw: float, a: float | None, ss: float, c: float) -> float:
    """k_F of figure 6.1; a = None means no transverse stiffeners near the load (h_w/a taken as 0)."""
    ratio = 0.0 if a is None else (hw / a) ** 2
    if load_type == "one_flange":
        return 6.0 + 2.0 * ratio
    if load_type == "both_flanges":
        return 3.5 + 2.0 * ratio
    return min(6.0, 2.0 + 6.0 * (ss + c) / hw)


def _loaded_length(load_type, ss, tf, m1, m2, a, k_f, modulus, tw, fyw, hw, c):
    if load_type != "unstiffened_end":
        ly = ss + 2.0 * tf * (1.0 + math.sqrt(m1 + m2))
        return ly if a is None else min(ly, a)
    le = min(k_f * modulus * tw**2 / (2.0 * fyw * hw), ss + c)
    return min(
        le + tf * math.sqrt(m1 / 2.0 + (le / tf) ** 2 + m2),
        le + tf * math.sqrt(m1 + m2),
    )


def _formula(v, ctx):
    hw, tw, fyw = v["web_depth"], v["web_thickness"], v["web_yield_strength"]
    bf, tf, fyf = v["flange_width"], v["flange_thickness"], v["flange_yield_strength"]
    ss, a, c, modulus = v["stiff_bearing_length"], v["stiffener_spacing"], v["end_distance"], v["elastic_modulus"]
    load_type = v["load_application"]
    if load_type == "unstiffened_end":
        if c is None:
            raise CalcError(
                "invalid_value",
                "For a load next to an unstiffened end the distance from the end of the girder to the stiff "
                "bearing is needed.",
                hint="Enter end_distance (0 when the bearing starts at the end of the girder).",
            )
    else:
        c = 0.0
    if ss > hw:
        ctx.warn(
            "bearing_length_limited",
            f"The stiff bearing length is not taken larger than the web depth: {hw:.0f} mm is used instead "
            f"of {ss:.0f} mm.",
        )
        ss = hw
    k_f = buckling_coefficient(load_type, hw, a, ss, c)
    f_cr = 0.9 * k_f * modulus * tw**3 / hw
    m1 = fyf * bf / (fyw * tw)
    m2 = 0.02 * (hw / tf) ** 2
    ly = _loaded_length(load_type, ss, tf, m1, m2, a, k_f, modulus, tw, fyw, hw, c)
    lam = math.sqrt(ly * tw * fyw / f_cr)
    if lam <= 0.5:
        m2 = 0.0
        ly = _loaded_length(load_type, ss, tf, m1, m2, a, k_f, modulus, tw, fyw, hw, c)
        lam = math.sqrt(ly * tw * fyw / f_cr)
    chi = min(1.0, 0.5 / lam)
    l_eff = chi * ly
    resistance = fyw * l_eff * tw / v["gamma_m1"] * 1e-3
    out = {
        "force_resistance": resistance,
        "reduction_factor": chi,
        "effective_loaded_length": ly,
        "effective_length": l_eff,
        "slenderness": lam,
        "critical_force": f_cr * 1e-3,
        "buckling_coefficient": k_f,
        "m1": m1,
        "m2": m2,
    }
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design transverse force is {out['utilization']:.2f} times the resistance of the web.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 web resistance to a transverse force (patch loading)",
        version="1.0.0",
        summary=(
            "Design resistance of the web of a rolled beam or welded girder to a concentrated transverse "
            "force applied through a flange, EN 1993-1-5 section 6: F_Rd = f_yw·χ_F·ℓ_y·t_w/γ_M1. Covers the "
            "three types of load application of figure 6.1: a force on one flange resisted by shear in the "
            "web, opposite forces on both flanges, and a force next to an unstiffened end. Returns the "
            "resistance with k_F, F_cr, ℓ_y, λ_F and χ_F."
        ),
        keywords=(
            "patch loading",
            "transverse force resistance of web",
            "web crippling Eurocode",
            "EN 1993-1-5 section 6",
            "effective loaded length",
            "stiff bearing length",
            "concentrated load on girder without stiffener",
            "横向集中力腹板承载力",
            "局部承压 欧标",
            "腹板压屈",
            "集中荷载无加劲肋",
            "有效荷载长度",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param("flange_width", "Width of the loaded flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the loaded flange.", unit="mm", symbol="t_f", **_POS),
            Param("flange_yield_strength", "Yield strength of the loaded flange.", unit="MPa", symbol="f_yf", **_POS),
            Param(
                "stiff_bearing_length",
                "Length over which the load is effectively spread on the flange at a slope of 1:1 "
                "(figure 6.2). Zero for a knife-edge load or a bearing that rests at an angle.",
                unit="mm",
                symbol="s_s",
                hard_min=0.0,
            ),
            Param(
                "load_application",
                "Type of load application of figure 6.1: one_flange (type a, resisted by shear in the web), "
                "both_flanges (type b, carried straight through the web to the other flange) or "
                "unstiffened_end (type c, next to an end without a stiffener).",
                kind="choice",
                choices=("one_flange", "both_flanges", "unstiffened_end"),
            ),
            Param(
                "stiffener_spacing",
                "Distance between the transverse stiffeners on either side of the load, for types a and b. "
                "Leave out when there are none nearby; h_w/a is then taken as zero.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "end_distance",
                "Distance from the end of the girder to the stiff bearing, for type c.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="the value of EN 1993-1-1 clause 3.2.6 for structural steel",
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1 for buildings; the National Annex and "
                "the application part (for bridges, EN 1993-2) may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "design_force",
                "Design transverse force, for the utilization η_2.",
                unit="kN",
                symbol="F_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("force_resistance", "Design resistance to the transverse force.", "kN", "F_Rd"),
            Output("utilization", "Design force divided by the resistance, when given.", "1", "η_2"),
            Output("reduction_factor", "Reduction factor for local buckling.", "1", "χ_F"),
            Output("effective_loaded_length", "Effective loaded length.", "mm", "ℓ_y"),
            Output("effective_length", "Effective length for resistance.", "mm", "L_eff"),
            Output("slenderness", "Slenderness for the transverse force.", "1", "λ_F"),
            Output("critical_force", "Critical force.", "kN", "F_cr"),
            Output("buckling_coefficient", "Buckling coefficient of figure 6.1.", "1", "k_F", intermediate=True),
            Output("m1", "Parameter m_1.", "1", "m_1", intermediate=True),
            Output("m2", "Parameter m_2.", "1", "m_2", intermediate=True),
        ),
        formulas=(
            "F_Rd = f_yw·L_eff·t_w/γ_M1",
            "L_eff = χ_F·ℓ_y",
            "χ_F = 0.5/λ_F ≤ 1.0",
            "λ_F = √(ℓ_y·t_w·f_yw/F_cr)",
            "F_cr = 0.9·k_F·E·t_w³/h_w",
            "m_1 = f_yf·b_f/(f_yw·t_w)",
            "m_2 = 0.02·(h_w/t_f)²",
            "ℓ_y = s_s + 2·t_f·(1 + √(m_1 + m_2))",
        ),
        assumptions=(
            "k_F: 6 + 2·(h_w/a)² for a force on one flange; 3.5 + 2·(h_w/a)² for opposite forces on both "
            "flanges; 2 + 6·(s_s + c)/h_w, not more than 6, next to an unstiffened end.",
            "m_2 = 0 when λ_F ≤ 0.5. The calculation starts with m_2 from the expression above and repeats "
            "with m_2 = 0 if the slenderness comes out at 0.5 or less.",
            "For a force on one or both flanges ℓ_y is not taken larger than the distance between the "
            "adjacent transverse stiffeners. Next to an unstiffened end ℓ_y is the smaller of "
            "ℓ_e + t_f·√(m_1/2 + (ℓ_e/t_f)² + m_2) and ℓ_e + t_f·√(m_1 + m_2), with "
            "ℓ_e = k_F·E·t_w²/(2·f_yw·h_w) ≤ s_s + c.",
            "The stiff bearing length is not taken larger than h_w. The compression flange is adequately "
            "restrained laterally.",
        ),
        limitations=(
            "Webs with longitudinal stiffeners, box girders (where b_f is limited to 15·ε·t_f on each side "
            "of the web) and inclined webs are not covered.",
            "The interaction with bending moment and axial force of clause 7.2 is a separate check "
            "(G-5207). Several closely spaced forces have to be checked one by one and together.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5207", "mechanical/G-5101", "mechanical/G-5015"),
        formula=_formula,
    )
)
