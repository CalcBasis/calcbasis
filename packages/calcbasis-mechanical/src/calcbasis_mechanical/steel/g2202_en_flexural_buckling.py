"""mechanical/G-2202 — flexural buckling resistance of a compression member, EN 1993-1-1 clause 6.3.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2202"
IMPERFECTION = {"a0": 0.13, "a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1 (2005 edition)",
    note="Reduction factor χ for flexural buckling from the non-dimensional slenderness and the imperfection "
    "factor of the buckling curve (a0 0.13, a 0.21, b 0.34, c 0.49, d 0.76). Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18; clause numbers differ in the 2022 edition.",
)


def reduction_factor(slenderness: float, alpha: float) -> tuple[float, float]:
    """Φ and χ for a non-dimensional slenderness; χ = 1 at or below the 0.2 plateau."""
    phi = 0.5 * (1.0 + alpha * (slenderness - 0.2) + slenderness**2)
    if slenderness <= 0.2:
        return phi, 1.0
    return phi, min(1.0, 1.0 / (phi + math.sqrt(phi**2 - slenderness**2)))


def _formula(v, ctx):
    fy, e, area = v["yield_strength"], v["elastic_modulus"], v["area"]
    a_eff = area if v["effective_area"] is None else v["effective_area"]
    if a_eff > area:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the effective area ({a_eff:g} mm²) is larger than the "
            f"gross area ({area:g} mm²). No result is returned.",
            hint="effective_area is the reduced area of a class 4 section; leave it out for classes 1 to 3.",
        )
    lam1 = math.pi * math.sqrt(e / fy)
    geometric = v["buckling_length"] / v["radius_of_gyration"]
    slenderness = geometric / lam1 * math.sqrt(a_eff / area)
    phi, chi = reduction_factor(slenderness, IMPERFECTION[v["buckling_curve"]])
    resistance = chi * a_eff * fy / v["gamma_m1"] / 1000.0
    out = {
        "slenderness": slenderness,
        "reduction_factor": chi,
        "buckling_resistance": resistance,
        "critical_force": math.pi**2 * e * area / geometric**2 / 1000.0,
        "geometric_slenderness": geometric,
        "reference_slenderness": lam1,
        "phi": phi,
    }
    if slenderness <= 0.2:
        ctx.warn(
            "buckling_may_be_ignored",
            "The non-dimensional slenderness is 0.2 or less: χ = 1 and only the cross-section check applies.",
        )
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design force is {out['utilization']:.2f} times the buckling resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flexural buckling resistance N_b,Rd (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Design buckling resistance of a uniform steel member in axial compression by EN 1993-1-1 clause "
            "6.3.1: the non-dimensional slenderness from the buckling length and radius of gyration, the "
            "reduction factor χ for the chosen buckling curve (a0, a, b, c or d) and N_b,Rd = χ·A·f_y/γ_M1. "
            "For a class 4 section give the effective area as well. Check each axis with its own buckling "
            "length and curve; torsional and torsional-flexural buckling are not covered."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "flexural buckling",
            "buckling resistance",
            "Nb,Rd",
            "buckling curve",
            "reduction factor chi",
            "non-dimensional slenderness",
            "column buckling",
            "欧标",
            "欧洲规范",
            "轴心受压",
            "受压构件",
            "弯曲屈曲",
            "屈曲曲线",
            "稳定系数",
            "柱稳定",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Yield strength f_y for the steel grade and thickness, for example 355 MPa for S355 up to 40 mm "
                "(EN 1993-1-1 table 3.1). No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
            ),
            Param(
                "buckling_length",
                "Buckling length L_cr in the plane considered.",
                unit="mm",
                symbol="L_cr",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration of the gross section about the axis of buckling.",
                unit="mm",
                symbol="i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "buckling_curve",
                "Buckling curve from EN 1993-1-1 table 6.2 for the section type, axis, thickness and grade. "
                "No default: it depends on the section.",
                kind="choice",
                choices=tuple(IMPERFECTION),
            ),
            Param(
                "effective_area",
                "Effective area A_eff of a class 4 section. Optional: left out, the section is taken as class 1, 2 or 3.",
                unit="mm**2",
                symbol="A_eff",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="design value for steel in EN 1993-1-1 clause 3.2.6",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1 for member instability.",
                symbol="γ_M1",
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
            Output("buckling_resistance", "Design buckling resistance.", "kN", "N_b,Rd"),
            Output("reduction_factor", "Reduction factor for flexural buckling.", "1", "χ"),
            Output("slenderness", "Non-dimensional slenderness.", "1", "λ̄"),
            Output("critical_force", "Elastic critical force of the gross section.", "kN", "N_cr"),
            Output("utilization", "N_Ed / N_b,Rd (when the force is given).", "1"),
            Output("geometric_slenderness", "L_cr / i.", "1", intermediate=True),
            Output("reference_slenderness", "λ_1 = π·√(E/f_y).", "1", "λ_1", intermediate=True),
            Output("phi", "Intermediate value Φ.", "1", "Φ", intermediate=True),
        ),
        formulas=(
            "λ_1 = π·√(E/f_y)",
            "λ̄ = (L_cr/i)/λ_1 · √(A_eff/A)",
            "Φ = 0.5·(1 + α·(λ̄ − 0.2) + λ̄²)",
            "χ = 1/(Φ + √(Φ² − λ̄²)) ≤ 1;   χ = 1 for λ̄ ≤ 0.2",
            "N_b,Rd = χ·A_eff·f_y/γ_M1",
            "N_cr = π²·E·A/(L_cr/i)²",
        ),
        assumptions=(
            "Uniform member in constant axial compression; A_eff = A for classes 1 to 3.",
            "Flexural buckling in the plane whose buckling length and radius of gyration are given.",
        ),
        limitations=(
            "No torsional or torsional-flexural buckling, and no shift of the centroid of a class 4 section.",
            "The buckling curve is an input; it is not selected from the section type here.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2501", "mechanical/G-2101", "mechanical/G-2302", "mechanical/G-1201"),
        formula=_formula,
    )
)
