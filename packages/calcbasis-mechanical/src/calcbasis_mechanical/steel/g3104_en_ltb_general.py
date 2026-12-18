"""mechanical/G-3104 — lateral-torsional buckling resistance, general case, EN 1993-1-1 clause 6.3.2.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3104"
ALPHA_LT = {"a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.2.1 and 6.3.2.2, tables 6.3 and 6.4 (2005 edition)",
    note="M_b,Rd = χ_LT·W_y·f_y/γ_M1 with χ_LT from the slenderness λ̄_LT = √(W_y·f_y/M_cr) and the imperfection "
    "factor of the lateral-torsional buckling curve (a 0.21, b 0.34, c 0.49, d 0.76). Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18; the 2022 edition uses a different formulation.",
)


def slenderness(modulus: float, fy: float, mcr: float) -> float:
    """λ̄_LT from W_y in mm³, f_y in MPa and M_cr in kN·m."""
    return math.sqrt(modulus * fy / (mcr * 1.0e6))


def reduction_factor(lam: float, alpha: float, plateau: float = 0.2, beta: float = 1.0) -> tuple[float, float]:
    """Φ_LT and χ_LT; plateau 0.2 and β = 1 give the general case, 0.4 and 0.75 the rolled-section case."""
    phi = 0.5 * (1.0 + alpha * (lam - plateau) + beta * lam**2)
    chi = 1.0 / (phi + math.sqrt(phi**2 - beta * lam**2))
    return phi, min(1.0, chi)


def _formula(v, ctx):
    modulus, fy = v["section_modulus"], v["yield_strength"]
    lam = slenderness(modulus, fy, v["critical_moment"])
    phi, chi = reduction_factor(lam, ALPHA_LT[v["buckling_curve"]])
    resistance = chi * modulus * fy / v["gamma_m1"] / 1.0e6
    out = {"buckling_resistance": resistance, "reduction_factor": chi, "slenderness": lam, "phi": phi}
    if v["design_moment"] is not None:
        out["utilization"] = v["design_moment"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design moment is {out['utilization']:.2f} times the lateral-torsional buckling resistance.",
            )
    return out


def common_inputs(curve_text: str) -> tuple[Param, ...]:
    return (
        Param(
            "section_modulus",
            "Section modulus W_y about the major axis for the class of the section: W_pl,y for class 1 or 2, "
            "W_el,y for class 3, W_eff,y for class 4.",
            unit="mm**3",
            symbol="W_y",
            hard_min=0.0,
            hard_min_exclusive=True,
        ),
        Param(
            "yield_strength",
            "Yield strength f_y for the steel grade and thickness. No default: it depends on the steel.",
            unit="MPa",
            symbol="f_y",
            hard_min=0.0,
            hard_min_exclusive=True,
            soft_min=200.0,
            soft_max=700.0,
            range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
        ),
        Param(
            "critical_moment",
            "Elastic critical moment M_cr for lateral-torsional buckling, from the gross section, the loading, "
            "the moment distribution and the lateral restraints.",
            unit="kN*m",
            symbol="M_cr",
            hard_min=0.0,
            hard_min_exclusive=True,
        ),
        Param(
            "buckling_curve",
            curve_text,
            kind="choice",
            choices=tuple(ALPHA_LT),
        ),
        Param(
            "gamma_m1",
            "Partial factor γ_M1 for member instability.",
            symbol="γ_M1",
            default=1.0,
            default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
            hard_min=1.0,
            hard_max=1.5,
        ),
        Param(
            "design_moment",
            "Design bending moment M_Ed, the largest in the segment. Optional.",
            unit="kN*m",
            symbol="M_Ed",
            required=False,
            hard_min=0.0,
            hard_min_exclusive=True,
        ),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling resistance, general case (EN 1993-1-1 6.3.2.2)",
        version="1.0.0",
        summary=(
            "Design buckling resistance M_b,Rd of a laterally unrestrained steel beam by the general case of "
            "EN 1993-1-1 clause 6.3.2.2: the slenderness λ̄_LT = √(W_y·f_y/M_cr), the reduction factor χ_LT for "
            "the lateral-torsional buckling curve a, b, c or d, and M_b,Rd = χ_LT·W_y·f_y/γ_M1. The elastic "
            "critical moment M_cr is an input. For rolled and equivalent welded sections the method of clause "
            "6.3.2.3 (G-3105) usually gives a higher resistance."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "lateral-torsional buckling",
            "LTB",
            "Mb,Rd",
            "chi LT",
            "critical moment Mcr",
            "unrestrained beam",
            "欧标",
            "侧扭屈曲",
            "弯扭屈曲",
            "梁整体稳定",
            "整体稳定系数",
            "临界弯矩",
        ),
        inputs=common_inputs(
            "Lateral-torsional buckling curve from table 6.4. Rolled I sections: a for h/b ≤ 2, b for h/b > 2. "
            "Welded I sections: c for h/b ≤ 2, d for h/b > 2. Other cross-sections: d. No default: it depends "
            "on the section."
        ),
        outputs=(
            Output("buckling_resistance", "Design lateral-torsional buckling resistance.", "kN*m", "M_b,Rd"),
            Output("reduction_factor", "Reduction factor for lateral-torsional buckling.", "1", "χ_LT"),
            Output("slenderness", "Non-dimensional slenderness √(W_y·f_y/M_cr).", "1", "λ̄_LT"),
            Output("utilization", "M_Ed/M_b,Rd (when the moment is given).", "1"),
            Output("phi", "Auxiliary value Φ_LT.", "1", "Φ_LT", intermediate=True),
        ),
        formulas=(
            "λ̄_LT = √(W_y·f_y/M_cr)",
            "Φ_LT = 0.5·(1 + α_LT·(λ̄_LT − 0.2) + λ̄_LT²)",
            "χ_LT = 1/(Φ_LT + √(Φ_LT² − λ̄_LT²)) ≤ 1",
            "M_b,Rd = χ_LT·W_y·f_y/γ_M1",
            "α_LT = 0.21 (a), 0.34 (b), 0.49 (c), 0.76 (d)",
        ),
        assumptions=(
            "Uniform member bent about its major axis, with the ends of the segment restrained against twist.",
        ),
        limitations=(
            "M_cr is not calculated here.",
            "Bending only: members with axial force follow clause 6.3.3.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3105", "mechanical/G-3101", "mechanical/G-1403", "mechanical/G-3001"),
        formula=_formula,
    )
)
