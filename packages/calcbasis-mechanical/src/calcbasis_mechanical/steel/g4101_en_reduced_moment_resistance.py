"""mechanical/G-4101 — plastic moment resistance reduced by axial force, EN 1993-1-1 clause 6.2.9.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4101"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.9.1",
    note="Reduced plastic moment resistances M_N,y,Rd and M_N,z,Rd of class 1 and 2 doubly symmetric I and H "
    "sections and rectangular hollow sections under axial force, and the biaxial bending criterion "
    "(M_y,Ed/M_N,y,Rd)^α + (M_z,Ed/M_N,z,Rd)^β ≤ 1. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def reduced_moments(section, n, a_w, a_f, mpl_y, mpl_z, small_y, small_z):
    """M_N,y,Rd and M_N,z,Rd (M_N,z is None without M_pl,z)."""
    if section == "i_section":
        mn_y = mpl_y if small_y else min(mpl_y, mpl_y * (1.0 - n) / (1.0 - 0.5 * a_w))
        if mpl_z is None:
            return mn_y, None
        if small_z or n <= a_w:
            return mn_y, mpl_z
        return mn_y, mpl_z * (1.0 - ((n - a_w) / (1.0 - a_w)) ** 2)
    mn_y = min(mpl_y, mpl_y * (1.0 - n) / (1.0 - 0.5 * a_w))
    mn_z = None if mpl_z is None else min(mpl_z, mpl_z * (1.0 - n) / (1.0 - 0.5 * a_f))
    return mn_y, mn_z


def _formula(v, ctx):
    fyd = v["yield_strength"] / v["gamma_m0"]
    area, b, h, tf, tw = v["area"], v["width"], v["depth"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * b * tf >= area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the two flanges (2·b·t_f = {2.0 * b * tf:g} mm²) are not "
            f"smaller than the area ({area:g} mm²). No result is returned.",
            hint="Check the area, the width and the flange thickness.",
        )
    npl = area * fyd / 1000.0
    n = v["design_axial"] / npl
    if n >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the axial force ({v['design_axial']:g} kN) is not below "
            f"the plastic resistance N_pl,Rd = {npl:.0f} kN, so no moment can be carried. No result is returned.",
            hint="The section fails under the axial force alone.",
        )
    section = v["section"]
    a_w = min((area - 2.0 * b * tf) / area, 0.5)
    a_f = min(max(area - 2.0 * h * tw, 0.0) / area, 0.5)
    web_force = (h - 2.0 * tf) * tw * fyd / 1000.0
    small_y = section == "i_section" and n <= 0.25 and v["design_axial"] <= 0.5 * web_force
    small_z = section == "i_section" and v["design_axial"] <= web_force
    mpl_y = v["plastic_modulus_y"] * fyd / 1.0e6
    mpl_z = None if v["plastic_modulus_z"] is None else v["plastic_modulus_z"] * fyd / 1.0e6
    mn_y, mn_z = reduced_moments(section, n, a_w, a_f, mpl_y, mpl_z, small_y, small_z)
    out = {"reduced_moment_y": mn_y, "axial_ratio": n, "plastic_axial_resistance": npl, "web_area_ratio": a_w}
    if mn_z is not None:
        out["reduced_moment_z"] = mn_z
    my, mz = v["design_moment_y"], v["design_moment_z"]
    if mz is not None and mz > 0.0 and mn_z is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs plastic_modulus_z when design_moment_z is given. No result is returned.",
            hint="Give the plastic section modulus W_pl,z.",
        )
    if my is not None or mz is not None:
        if section == "i_section":
            alpha, beta = 2.0, max(5.0 * n, 1.0)
        else:
            alpha = beta = min(1.66 / (1.0 - 1.13 * n**2), 6.0) if 1.13 * n**2 < 1.0 else 6.0
        utilization = ((my or 0.0) / mn_y) ** alpha
        if mz:
            utilization += (mz / mn_z) ** beta
        out.update({"utilization": utilization, "alpha": alpha, "beta": beta})
        if utilization > 1.0:
            ctx.warn("resistance_exceeded", f"The bending and axial force check fails: criterion {utilization:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moment resistance reduced by axial force (EN 1993-1-1 6.2.9.1)",
        version="1.0.0",
        summary=(
            "Plastic moment resistance of a class 1 or 2 steel cross-section reduced for axial force by EN 1993-1-1 "
            "clause 6.2.9.1, for doubly symmetric I and H sections and rectangular hollow sections: "
            "M_N,y,Rd = M_pl,y,Rd·(1 − n)/(1 − 0.5·a) and the matching rule about the z axis, with n = N_Ed/N_pl,Rd. "
            "With design moments it also evaluates the biaxial criterion (M_y,Ed/M_N,y,Rd)^α + (M_z,Ed/M_N,z,Rd)^β ≤ 1."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.9",
            "bending and axial force",
            "reduced moment resistance",
            "MN,Rd",
            "biaxial bending",
            "欧标",
            "弯矩与轴力",
            "压弯截面承载力",
            "折减塑性弯矩",
            "双向受弯",
        ),
        inputs=(
            Param(
                "section",
                "i_section: rolled or welded doubly symmetric I or H section. rectangular_hollow: rectangular hollow "
                "section or welded box of uniform flange and web thickness.",
                kind="choice",
                choices=("i_section", "rectangular_hollow"),
            ),
            Param(
                "design_axial", "Design axial force, tension or compression.", unit="kN", symbol="N_Ed", hard_min=0.0
            ),
            Param("area", "Gross cross-sectional area.", unit="mm**2", symbol="A", **_POS),
            Param("width", "Overall width of the section (flange width).", unit="mm", symbol="b", **_POS),
            Param("depth", "Overall depth of the section.", unit="mm", symbol="h", **_POS),
            Param(
                "flange_thickness",
                "Flange thickness (wall thickness for a hollow section).",
                unit="mm",
                symbol="t_f",
                **_POS,
            ),
            Param(
                "web_thickness", "Web thickness (wall thickness for a hollow section).", unit="mm", symbol="t_w", **_POS
            ),
            Param(
                "plastic_modulus_y",
                "Plastic section modulus about the y-y axis.",
                unit="mm**3",
                symbol="W_pl,y",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength for the grade and thickness, for example 355 MPa for S355 up to 16 mm. No default: "
                "it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels to EN 10025 and EN 10210 lie in this range.",
                **_POS,
            ),
            Param(
                "plastic_modulus_z",
                "Plastic section modulus about the z-z axis. Optional: needed for M_N,z,Rd.",
                unit="mm**3",
                symbol="W_pl,z",
                required=False,
                **_POS,
            ),
            Param(
                "design_moment_y",
                "Design moment about the y-y axis. Optional.",
                unit="kN*m",
                symbol="M_y,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "design_moment_z",
                "Design moment about the z-z axis. Optional.",
                unit="kN*m",
                symbol="M_z,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gamma_m0",
                "Partial factor for cross-section resistance.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the recommended value of EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("reduced_moment_y", "Moment resistance about y-y reduced by the axial force.", "kN*m", "M_N,y,Rd"),
            Output(
                "reduced_moment_z",
                "Moment resistance about z-z reduced by the axial force (when W_pl,z is given).",
                "kN*m",
                "M_N,z,Rd",
            ),
            Output("utilization", "Value of the bending criterion (when a design moment is given).", "1"),
            Output("axial_ratio", "n = N_Ed/N_pl,Rd.", "1", "n"),
            Output("plastic_axial_resistance", "N_pl,Rd = A·f_y/γ_M0.", "kN", "N_pl,Rd", intermediate=True),
            Output("web_area_ratio", "a = (A − 2·b·t_f)/A, at most 0.5.", "1", "a", intermediate=True),
            Output("alpha", "Exponent of the y-y term.", "1", "α", intermediate=True),
            Output("beta", "Exponent of the z-z term.", "1", "β", intermediate=True),
        ),
        formulas=(
            "n = N_Ed/N_pl,Rd,   N_pl,Rd = A·f_y/γ_M0,   a = (A − 2·b·t_f)/A ≤ 0.5",
            "I section: M_N,y,Rd = M_pl,y,Rd·(1 − n)/(1 − 0.5·a) ≤ M_pl,y,Rd",
            "I section, n ≤ a: M_N,z,Rd = M_pl,z,Rd",
            "I section, n > a: M_N,z,Rd = M_pl,z,Rd·[1 − ((n − a)/(1 − a))²]",
            "I section, no reduction about y-y when N_Ed ≤ 0.25·N_pl,Rd and N_Ed ≤ 0.5·h_w·t_w·f_y/γ_M0",
            "I section, no reduction about z-z when N_Ed ≤ h_w·t_w·f_y/γ_M0",
            "hollow section: M_N,y,Rd = M_pl,y,Rd·(1 − n)/(1 − 0.5·a_w),   a_w = (A − 2·b·t_f)/A ≤ 0.5",
            "hollow section: M_N,z,Rd = M_pl,z,Rd·(1 − n)/(1 − 0.5·a_f),   a_f = (A − 2·h·t_w)/A ≤ 0.5",
            "(M_y,Ed/M_N,y,Rd)^α + (M_z,Ed/M_N,z,Rd)^β ≤ 1",
            "I section: α = 2, β = 5·n ≥ 1",
            "hollow section: α = β = 1.66/(1 − 1.13·n²) ≤ 6",
        ),
        assumptions=(
            "Class 1 or 2 cross-section; fastener holes are ignored.",
            "The web depth is taken as h_w = h − 2·t_f.",
        ),
        limitations=(
            "Class 3 and 4 sections need the stress checks of clauses 6.2.9.2 and 6.2.9.3.",
            "High shear (V_Ed above half of V_pl,Rd) needs the reduced yield strength of clause 6.2.10.",
            "This is a cross-section check; member buckling (clause 6.3.3, G-4105) is separate.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3101", "mechanical/G-2201", "mechanical/G-4105", "mechanical/G-3103"),
        formula=_formula,
    )
)
