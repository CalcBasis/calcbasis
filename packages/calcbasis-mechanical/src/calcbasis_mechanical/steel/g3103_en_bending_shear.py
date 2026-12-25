"""mechanical/G-3103 — bending resistance reduced for shear, EN 1993-1-1 clause 6.2.8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3103"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.8 (2005 edition)",
    note="When V_Ed exceeds half of V_pl,Rd the yield strength of the shear area is reduced by (1 − ρ), ρ = (2·V_Ed/V_pl,Rd − 1)²; for I sections with equal flanges bent about the major axis M_y,V,Rd = (W_pl,y − ρ·A_w²/(4·t_w))·f_y/γ_M0, not more than M_y,c,Rd, with A_w = h_w·t_w. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    ratio = v["design_shear"] / v["shear_resistance"]
    if ratio > 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the design shear is {ratio:.2f} times the plastic shear "
            "resistance, so the section fails in shear. No result is returned.",
            hint="The shear check (G-3406) must pass before the bending resistance can be reduced for shear.",
        )
    rho = (2.0 * ratio - 1.0) ** 2 if ratio > 0.5 else 0.0
    web_area = v["web_depth"] * v["web_thickness"]
    full = v["plastic_modulus"] * v["yield_strength"] / v["gamma_m0"] / 1.0e6
    reduced_modulus = v["plastic_modulus"] - rho * web_area**2 / (4.0 * v["web_thickness"])
    if reduced_modulus <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web alone has a larger plastic modulus than plastic_modulus. No result is returned.",
            hint="Check plastic_modulus, web_depth and web_thickness: they must belong to one section.",
        )
    resistance = min(full, reduced_modulus * v["yield_strength"] / v["gamma_m0"] / 1.0e6)
    out = {"bending_resistance": resistance, "rho": rho, "unreduced_resistance": full, "shear_ratio": ratio}
    if v["design_moment"] is not None:
        out["utilization"] = v["design_moment"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design moment is {out['utilization']:.2f} times the bending resistance reduced for shear.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending resistance reduced for shear M_y,V,Rd (EN 1993-1-1)",
        version="1.0.1",
        summary=(
            "Design bending resistance of an I section with equal flanges, bent about its major axis, in the "
            "presence of shear by EN 1993-1-1 clause 6.2.8. Up to half the plastic shear resistance the shear "
            "has no effect. Above it the factor ρ = (2·V_Ed/V_pl,Rd − 1)² reduces the contribution of the web: "
            "M_y,V,Rd = (W_pl,y − ρ·A_w²/(4·t_w))·f_y/γ_M0, with A_w = h_w·t_w."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "bending and shear",
            "high shear",
            "rho reduction",
            "My,V,Rd",
            "moment shear interaction",
            "欧标",
            "弯剪共同作用",
            "弯剪相关",
            "受弯承载力折减",
            "高剪力",
        ),
        inputs=(
            Param("design_shear", "Design shear force V_Ed at the section.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param(
                "shear_resistance",
                "Plastic shear resistance V_pl,Rd of the section (G-3406).",
                unit="kN",
                symbol="V_pl,Rd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plastic_modulus",
                "Plastic section modulus about the major axis.",
                unit="mm**3",
                symbol="W_pl,y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_depth",
                "Depth of the web between the flanges.",
                unit="mm",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "yield_strength",
                "Yield strength f_y for the steel grade and thickness, for example 355 MPa for S355 up to 40 mm. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0 for cross-section resistance.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "design_moment",
                "Design bending moment M_Ed at the same section. Optional.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_resistance", "Design bending resistance allowing for shear.", "kN*m", "M_y,V,Rd"),
            Output("rho", "Reduction factor (2·V_Ed/V_pl,Rd − 1)², zero up to half the shear resistance.", "1", "ρ"),
            Output("utilization", "M_Ed/M_y,V,Rd (when the moment is given).", "1"),
            Output("unreduced_resistance", "W_pl,y·f_y/γ_M0.", "kN*m", "M_y,c,Rd", intermediate=True),
            Output("shear_ratio", "V_Ed/V_pl,Rd.", "1", intermediate=True),
        ),
        formulas=(
            "V_Ed ≤ 0.5·V_pl,Rd:   ρ = 0",
            "V_Ed > 0.5·V_pl,Rd:   ρ = (2·V_Ed/V_pl,Rd − 1)²",
            "M_y,V,Rd = (W_pl,y − ρ·A_w²/(4·t_w))·f_y/γ_M0 ≤ M_y,c,Rd,   A_w = h_w·t_w",
        ),
        assumptions=(
            "Class 1 or 2 I section with equal flanges, bent about the major axis, without torsion or axial force.",
        ),
        limitations=(
            "Other sections reduce the yield strength of the shear area by (1 − ρ) and need their own modulus.",
            "Where shear buckling reduces the section resistance, EN 1993-1-5 applies.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3406", "mechanical/G-3101", "mechanical/G-3104"),
        formula=_formula,
    )
)
