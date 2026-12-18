"""mechanical/G-2201 — compression resistance of a cross-section, EN 1993-1-1 clause 6.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2201"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.4 (2005 edition)",
    note="N_c,Rd = A·f_y/γ_M0 for class 1, 2 and 3 cross-sections and A_eff·f_y/γ_M0 for class 4. Method "
    "cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    area = v["area"]
    a_eff = area if v["effective_area"] is None else v["effective_area"]
    if a_eff > area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the effective area ({a_eff:g} mm²) is larger than the "
            f"gross area ({area:g} mm²). No result is returned.",
            hint="effective_area is the reduced area of a class 4 section; leave it out for classes 1 to 3.",
        )
    resistance = a_eff * v["yield_strength"] / v["gamma_m0"] / 1000.0
    out = {"compression_resistance": resistance, "area_used": a_eff}
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design force is {out['utilization']:.2f} times the cross-section resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section compression resistance N_c,Rd (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Design resistance of a steel cross-section to uniform compression by EN 1993-1-1 clause 6.2.4: "
            "N_c,Rd = A·f_y/γ_M0 for class 1, 2 and 3 sections, and A_eff·f_y/γ_M0 for class 4. This is the "
            "squash load of the section; a member of any length must also be checked for buckling, which "
            "usually governs."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "compression resistance",
            "Nc,Rd",
            "squash load",
            "cross-section resistance",
            "欧标",
            "截面受压承载力",
            "轴心受压",
            "受压构件",
            "截面强度",
        ),
        inputs=(
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "yield_strength",
                "Yield strength f_y for the grade and thickness. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_area",
                "Effective area A_eff of a class 4 section. Optional: left out, the section is class 1, 2 or 3.",
                unit="mm**2",
                symbol="A_eff",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0 for resistance of cross-sections.",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value of EN 1993-1-1 for buildings; the National Annex may set another",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "design_force",
                "Design axial compression N_Ed. Optional.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("compression_resistance", "Design compression resistance of the cross-section.", "kN", "N_c,Rd"),
            Output("utilization", "N_Ed / N_c,Rd (when the force is given).", "1"),
            Output(
                "area_used", "Area the resistance is based on: A, or A_eff for class 4.", "mm**2", intermediate=True
            ),
        ),  # fmt: skip
        formulas=(
            "N_c,Rd = A·f_y/γ_M0   (classes 1, 2 and 3)",
            "N_c,Rd = A_eff·f_y/γ_M0   (class 4)",
        ),
        assumptions=("Uniform compression; fastener holes are filled, so no deduction is made for them.",),
        limitations=(
            "Cross-section resistance only: member buckling (clause 6.3.1) is a separate check.",
            "The shift of the centroid of a class 4 section, which adds a bending moment, is not included.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2202", "mechanical/G-1403", "mechanical/G-2002"),
        formula=_formula,
    )
)
