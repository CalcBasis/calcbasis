"""mechanical/G-4103 — bending, shear and axial force together, EN 1993-1-1 clause 6.2.10."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4103"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.10, with 6.2.8 and 6.2.1(7) (2005 edition)",
    note="When V_Ed exceeds half of V_pl,Rd, the resistance to moment and axial force is found with the yield "
    "strength of the shear area reduced to (1 − ρ)·f_y, ρ = (2·V_Ed/V_pl,Rd − 1)². The clause does not give "
    "closed formulae; here the axial resistance is taken as (A − ρ·A_v)·f_y/γ_M0, the moment resistance of an "
    "I section as in 6.2.8, and the two are combined by the linear sum of 6.2.1(7), which is on the safe side. "
    "Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def shear_reduction(ratio):
    """ρ of clause 6.2.8(3) for V_Ed/V_pl,Rd = ratio."""
    return (2.0 * ratio - 1.0) ** 2 if ratio > 0.5 else 0.0


def _formula(v, ctx):
    ratio = v["design_shear"] / v["shear_resistance"]
    if ratio > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the design shear is {ratio:.2f} times the plastic shear "
            "resistance, so the section fails in shear. No result is returned.",
            hint="The shear check (G-3406) must pass before the resistance can be reduced for shear.",
        )
    if v["shear_area"] > v["area"]:
        raise CalcError(
            "out_of_scope",
            "The shear area is larger than the gross area.",
            hint="Give the gross area A and the shear area A_v of the same cross-section.",
        )
    rho = shear_reduction(min(ratio, 1.0))
    fyd = v["yield_strength"] / v["gamma_m0"]
    axial_res = (v["area"] - rho * v["shear_area"]) * fyd / 1000.0
    web_area = v["web_depth"] * v["web_thickness"]
    full = v["plastic_modulus"] * fyd / 1.0e6
    moment_res = min(full, (v["plastic_modulus"] - rho * web_area**2 / (4.0 * v["web_thickness"])) * fyd / 1.0e6)
    if moment_res <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The reduced plastic modulus is not positive; the web dimensions do not match the plastic modulus.",
            hint="Check web_depth, web_thickness and plastic_modulus.",
        )
    axial_term = v["design_axial"] / axial_res
    moment_term = v["design_moment"] / moment_res
    utilization = axial_term + moment_term
    if rho == 0.0:
        ctx.warn(
            "shear_has_no_effect",
            f"V_Ed/V_pl,Rd = {ratio:.2f} is not above 0.5, so shear does not reduce the resistance. The less "
            "conservative rules of clause 6.2.9 (G-4101) may be used instead of the linear sum.",
        )
    if utilization > 1.0 + 1e-9:
        ctx.warn("resistance_exceeded", f"The interaction value is {utilization:.2f}, above 1.0.")
    return {
        "utilization": utilization,
        "rho": rho,
        "reduced_yield_strength": (1.0 - rho) * v["yield_strength"],
        "axial_resistance": axial_res,
        "moment_resistance": moment_res,
        "axial_term": axial_term,
        "moment_term": moment_term,
        "shear_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending, shear and axial force (EN 1993-1-1 6.2.10)",
        version="1.0.0",
        summary=(
            "Cross-section check of an I or H section under major-axis bending, shear and axial force together, "
            "by EN 1993-1-1 clause 6.2.10. Above half the plastic shear resistance the shear area works at a "
            "reduced yield strength (1 − ρ)·f_y. The reduced axial and moment resistances are then combined by "
            "the safe-side linear sum."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "bending shear axial",
            "6.2.10",
            "reduced yield strength",
            "high shear interaction",
            "M N V interaction",
            "rho shear",
            "欧标",
            "弯剪轴共同作用",
            "截面校核",
            "折减屈服强度",
            "高剪力",
        ),
        inputs=(
            Param("design_axial", "Design axial force (magnitude).", unit="kN", symbol="N_Ed", hard_min=0.0),
            Param("design_moment", "Design moment about the major axis.", unit="kN*m", symbol="M_y,Ed", hard_min=0.0),
            Param("design_shear", "Design shear force.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param(
                "shear_resistance",
                "Plastic shear resistance (G-3406).",
                unit="kN",
                symbol="V_pl,Rd",
                **_POS,
            ),
            Param("area", "Gross area of the cross-section.", unit="mm**2", symbol="A", **_POS),
            Param("shear_area", "Shear area.", unit="mm**2", symbol="A_v", **_POS),
            Param(
                "plastic_modulus",
                "Plastic section modulus about the major axis.",
                unit="mm**3",
                symbol="W_pl,y",
                **_POS,
            ),
            Param("web_depth", "Depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "gamma_m0",
                "Partial factor for resistance of cross-sections.",
                unit="1",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value of EN 1993-1-1; check the National Annex",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("utilization", "N_Ed/N_V,Rd + M_y,Ed/M_y,V,Rd; must not exceed 1.0.", "1"),
            Output("rho", "Shear reduction factor ρ.", "1", "ρ", intermediate=True),
            Output(
                "reduced_yield_strength",
                "Yield strength of the shear area, (1 − ρ)·f_y.",
                "MPa",
                "f_y,red",
                intermediate=True,
            ),
            Output("axial_resistance", "Axial resistance reduced for shear.", "kN", "N_V,Rd", intermediate=True),
            Output("moment_resistance", "Moment resistance reduced for shear.", "kN*m", "M_y,V,Rd", intermediate=True),
            Output("axial_term", "N_Ed/N_V,Rd.", "1", intermediate=True),
            Output("moment_term", "M_y,Ed/M_y,V,Rd.", "1", intermediate=True),
            Output("shear_ratio", "V_Ed/V_pl,Rd.", "1", intermediate=True),
        ),
        formulas=(
            "ρ = (2·V_Ed/V_pl,Rd − 1)² when V_Ed > 0.5·V_pl,Rd, otherwise 0",
            "N_V,Rd = (A − ρ·A_v)·f_y/γ_M0",
            "M_y,V,Rd = (W_pl,y − ρ·(h_w·t_w)²/(4·t_w))·f_y/γ_M0",
            "N_Ed/N_V,Rd + M_y,Ed/M_y,V,Rd ≤ 1.0",
        ),
        assumptions=(
            "Class 1 or 2 I or H section with equal flanges, bent about the major axis.",
            "The linear sum is used for the moment and axial force; it is on the safe side of the plastic "
            "interaction of clause 6.2.9.",
        ),
        limitations=(
            "Member buckling is not covered (G-4105).",
            "Shear buckling of slender webs and torsion are outside this calculation.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3103", "mechanical/G-4101", "mechanical/G-4104"),
        formula=_formula,
    )
)
