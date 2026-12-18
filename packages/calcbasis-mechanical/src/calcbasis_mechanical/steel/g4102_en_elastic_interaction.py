"""mechanical/G-4102 — bending and axial force on class 3 cross-sections, EN 1993-1-1 clause 6.2.9.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4102"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.9.2",
    note="For class 3 cross-sections without shear, the largest longitudinal stress σ_x,Ed from the axial force "
    "and the moments must not exceed f_y/γ_M0. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    stress = v["design_axial"] * 1000.0 / v["area"] + v["design_moment_y"] * 1.0e6 / v["elastic_modulus_y"]
    mz = v["design_moment_z"]
    if mz is not None and mz > 0.0:
        if v["elastic_modulus_z"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs elastic_modulus_z when design_moment_z is given. No result is returned.",
                hint="Give the elastic section modulus W_el,z.",
            )
        stress += mz * 1.0e6 / v["elastic_modulus_z"]
    limit = v["yield_strength"] / v["gamma_m0"]
    out = {"utilization": stress / limit, "maximum_stress": stress, "design_yield": limit}
    if out["utilization"] > 1.0:
        ctx.warn("yield_exceeded", f"The largest stress is {out['utilization']:.2f} times f_y/γ_M0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending and axial force on class 3 sections (EN 1993-1-1 6.2.9.2)",
        version="1.0.0",
        summary=(
            "Elastic cross-section check of a class 3 steel section under axial force and bending by EN 1993-1-1 "
            "clause 6.2.9.2: the largest longitudinal stress, σ_x,Ed = N_Ed/A + M_y,Ed/W_el,y + M_z,Ed/W_el,z, "
            "must not exceed f_y/γ_M0. The terms are added as absolute values, which gives the stress at the "
            "corner where they all have the same sign."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.9.2",
            "class 3",
            "elastic stress check",
            "bending and axial force",
            "biaxial bending",
            "欧标",
            "3 类截面",
            "弹性应力校核",
            "弯矩与轴力",
            "压弯截面强度",
        ),
        inputs=(
            Param(
                "design_axial", "Design axial force, tension or compression.", unit="kN", symbol="N_Ed", hard_min=0.0
            ),
            Param("design_moment_y", "Design moment about the y-y axis.", unit="kN*m", symbol="M_y,Ed", hard_min=0.0),
            Param("area", "Cross-sectional area.", unit="mm**2", symbol="A", **_POS),
            Param(
                "elastic_modulus_y",
                "Smallest elastic section modulus about the y-y axis.",
                unit="mm**3",
                symbol="W_el,y",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength for the grade and thickness, for example 355 MPa for S355 up to 16 mm. No default.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels to EN 10025 and EN 10210 lie in this range.",
                **_POS,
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
                "elastic_modulus_z",
                "Smallest elastic section modulus about the z-z axis. Needed with design_moment_z.",
                unit="mm**3",
                symbol="W_el,z",
                required=False,
                **_POS,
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
            Output("utilization", "σ_x,Ed over f_y/γ_M0; at most 1.0 to pass.", "1"),
            Output("maximum_stress", "Largest longitudinal stress.", "MPa", "σ_x,Ed"),
            Output("design_yield", "f_y/γ_M0.", "MPa", intermediate=True),
        ),
        formulas=(
            "σ_x,Ed = N_Ed/A + M_y,Ed/W_el,y + M_z,Ed/W_el,z",
            "σ_x,Ed ≤ f_y/γ_M0",
        ),
        assumptions=(
            "Class 3 cross-section; the shear force is at most half the plastic shear resistance.",
            "Fastener holes are allowed for in the area and moduli where relevant.",
        ),
        limitations=(
            "Class 4 sections need effective properties and the moment from the shift of the centroid (6.2.9.3).",
            "Class 1 and 2 sections may use the plastic rules of clause 6.2.9.1 (G-4101), which give more.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4101", "mechanical/G-4111", "mechanical/G-4105"),
        formula=_formula,
    )
)
