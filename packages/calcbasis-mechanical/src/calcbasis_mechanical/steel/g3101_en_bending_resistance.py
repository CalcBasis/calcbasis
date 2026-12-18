"""mechanical/G-3101 — bending resistance of a cross-section, EN 1993-1-1 clause 6.2.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3101"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.5 (2005 edition)",
    note="M_c,Rd = W_pl·f_y/γ_M0 for class 1 and 2 cross-sections, W_el,min·f_y/γ_M0 for class 3 and "
    "W_eff,min·f_y/γ_M0 for class 4. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)

MODULUS = {1: "plastic_modulus", 2: "plastic_modulus", 3: "elastic_modulus", 4: "effective_modulus"}


def _formula(v, ctx):
    cls = v["section_class"]
    if cls not in (1.0, 2.0, 3.0, 4.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: section_class must be 1, 2, 3 or 4, not {cls:g}.",
            hint="Classify the section with G-1403 and give the whole number.",
        )
    name = MODULUS[int(cls)]
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a class {int(cls)} section needs {name}.",
            hint="Classes 1 and 2 use plastic_modulus, class 3 elastic_modulus, class 4 effective_modulus.",
        )
    modulus = v[name]
    resistance = modulus * v["yield_strength"] / v["gamma_m0"] / 1.0e6
    out = {"bending_resistance": resistance, "modulus_used": modulus}
    if v["design_moment"] is not None:
        out["utilization"] = v["design_moment"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design moment is {out['utilization']:.2f} times the cross-section resistance.",
            )
    return out


def _modulus(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="mm**3", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section bending resistance M_c,Rd (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Design resistance of a steel cross-section to bending about one principal axis by EN 1993-1-1 "
            "clause 6.2.5: the plastic resistance W_pl·f_y/γ_M0 for class 1 and 2 sections, the elastic "
            "resistance W_el,min·f_y/γ_M0 for class 3 and W_eff,min·f_y/γ_M0 for class 4. A beam that is not "
            "restrained along its compression flange must also be checked for lateral-torsional buckling."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "bending resistance",
            "Mc,Rd",
            "plastic moment resistance",
            "elastic moment resistance",
            "cross-section resistance",
            "欧标",
            "截面受弯承载力",
            "受弯承载力",
            "塑性弯矩",
            "弹性弯矩",
        ),
        inputs=(
            Param(
                "section_class",
                "Class of the cross-section in bending: 1, 2, 3 or 4 (see G-1403). No default: it depends on the section.",
                hard_min=1.0,
                hard_max=4.0,
            ),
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
            _modulus(
                "plastic_modulus",
                "Plastic section modulus about the axis of bending. Needed for classes 1 and 2.",
                "W_pl",
            ),
            _modulus(
                "elastic_modulus",
                "Smallest elastic section modulus about the axis of bending. Needed for class 3.",
                "W_el,min",
            ),
            _modulus(
                "effective_modulus",
                "Smallest section modulus of the effective cross-section (EN 1993-1-5). Needed for class 4.",
                "W_eff,min",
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
                "Design bending moment M_Ed. Optional.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_resistance", "Design bending resistance of the cross-section.", "kN*m", "M_c,Rd"),
            Output("utilization", "M_Ed/M_c,Rd (when the moment is given).", "1"),
            Output("modulus_used", "Section modulus used for the class.", "mm**3", intermediate=True),
        ),
        formulas=(
            "class 1 or 2: M_c,Rd = W_pl·f_y/γ_M0",
            "class 3: M_c,Rd = W_el,min·f_y/γ_M0",
            "class 4: M_c,Rd = W_eff,min·f_y/γ_M0",
        ),
        assumptions=(
            "Fastener holes in the tension flange satisfy clause 6.2.5(4), so they need no deduction.",
            "The shear force is below half the plastic shear resistance, so it does not reduce the moment resistance.",
        ),
        limitations=(
            "Bending about one axis without axial force; combined actions follow clauses 6.2.8 to 6.2.10.",
            "Cross-section resistance only: lateral-torsional buckling (6.3.2) is a separate check.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3104", "mechanical/G-3105", "mechanical/G-1403", "mechanical/G-1201"),
        formula=_formula,
    )
)
