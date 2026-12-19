"""mechanical/G-2305 — GB 50017 single angles connected by one leg: strength and stability reductions."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2305"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.6.1, expressions (7.6.1-2) to (7.6.1-4), and 7.6.3, expression (7.6.3)",
    note="Single-angle truss web members connected to a gusset plate by one leg: design strength times 0.85 "
    "for the section strength; stability reduction factor η = 0.6 + 0.0015·λ for equal angles, "
    "0.5 + 0.0025·λ for unequal angles connected by the short leg and 0.7 by the long leg, with λ not "
    "less than 20 and η not more than 1; and, when w/t exceeds 14·ε_k, the further factor "
    "ρ_e = 1.3 − 0.3·w/(14·t·ε_k) on the stability resistance. The stability check itself, (7.6.1-1), is "
    "not legible in the public copy; here η and ρ_e multiply the resistance φ·A·f of clause 7.2.1, which is "
    "how the text of 7.6.1 and 7.6.3 describes them. Method cited; text not reproduced. Checked against "
    "a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# angle type -> (constant, coefficient of λ)
ETA = {
    "equal": (0.6, 0.0015),
    "unequal_short_leg_connected": (0.5, 0.0025),
    "unequal_long_leg_connected": (0.7, 0.0),
}


def stability_reduction(angle_type: str, slenderness: float) -> float:
    """η of (7.6.1-2) to (7.6.1-4)."""
    constant, slope = ETA[angle_type]
    return min(constant + slope * max(slenderness, 20.0), 1.0)


def slender_leg_factor(width_ratio: float, eps: float) -> float:
    """ρ_e of (7.6.3); 1 up to w/t = 14·ε_k."""
    if width_ratio <= 14.0 * eps:
        return 1.0
    return 1.3 - 0.3 * width_ratio / (14.0 * eps)


def _formula(v, ctx):
    lam, phi, area, strength = v["slenderness"], v["stability_factor"], v["gross_area"], v["design_strength"]
    eta = stability_reduction(v["angle_type"], lam)
    out = {"stability_reduction": eta, "reduced_design_strength": 0.85 * strength}
    rho = 1.0
    width, thick, yield_strength = v["leg_flat_width"], v["thickness"], v["yield_strength"]
    given = [x is not None for x in (width, thick, yield_strength)]
    if any(given):
        if not all(given):
            raise CalcError(
                "invalid_value",
                "The leg slenderness check needs leg_flat_width, thickness and yield_strength together.",
                hint="Enter all three, or none to skip the check of clause 7.6.3.",
            )
        eps = math.sqrt(235.0 / yield_strength)
        rho = slender_leg_factor(width / thick, eps)
        if rho <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"w/t = {width / thick:.4g} is so large that the factor of clause 7.6.3 is not positive.",
                hint="Use a thicker angle.",
            )
        out["slender_leg_factor"] = rho
        out["steel_grade_factor"] = eps
    else:
        ctx.warn("leg_not_checked", "The leg width-to-thickness ratio was not given; ρ_e is taken as 1.")
    if phi is not None and area is not None:
        out["stability_resistance"] = eta * rho * phi * area * strength * 1e-3
    if area is not None:
        out["strength_resistance"] = 0.85 * area * strength * 1e-3
    force = v["axial_force"]
    if force is not None:
        if "stability_resistance" not in out:
            raise CalcError(
                "invalid_value",
                "A check against the axial force needs the stability factor and the gross area.",
                hint="Enter stability_factor and gross_area.",
            )
        out["utilization"] = force / out["stability_resistance"]
        if out["utilization"] > 1.0:
            ctx.warn("stability_exceeded", "The compression exceeds the reduced stability resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single angle connected by one leg: strength and stability reductions (GB 50017)",
        version="1.0.0",
        summary=(
            "Reductions for a single-angle truss web member fastened to a gusset plate by one leg, GB 50017 "
            "clauses 7.6.1 and 7.6.3: the 0.85 factor on the design strength, the stability reduction factor "
            "η by angle type and slenderness, and the factor ρ_e for a slender leg, with the reduced "
            "stability resistance."
        ),
        keywords=(
            "GB 50017 single angle one leg connected",
            "single angle strut eccentric connection",
            "angle web member reduction factor",
            "单边连接单角钢",
            "单角钢折减系数",
            "桁架单角钢腹杆",
            "单角钢压杆稳定",
        ),
        inputs=(
            Param(
                "angle_type",
                "equal, unequal_short_leg_connected or unequal_long_leg_connected.",
                kind="choice",
                choices=tuple(ETA),
            ),
            Param(
                "slenderness",
                "Slenderness of the angle; with no intermediate connection, from its minimum radius of gyration.",
                symbol="λ",
                **_POS,
            ),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "stability_factor",
                "Stability factor φ for that slenderness (G-2302).",
                symbol="φ",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param("gross_area", "Gross area of the angle.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "leg_flat_width",
                "Flat width w of the leg (b − 2t for a quick check).",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param("thickness", "Leg thickness.", unit="mm", symbol="t", required=False, **_POS),
            Param(
                "yield_strength",
                "Yield strength, for ε_k in the leg check.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force",
                "Design compression, to get a utilization.",
                unit="kN",
                symbol="N",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("stability_reduction", "Reduction factor on the stability resistance.", "1", "η"),
            Output("slender_leg_factor", "Further factor when w/t > 14·ε_k.", "1", "ρ_e"),
            Output("stability_resistance", "η·ρ_e·φ·A·f, when φ and A are given.", "kN", "N_b"),
            Output("utilization", "N divided by the stability resistance.", "1", "N/N_b"),
            Output("reduced_design_strength", "0.85·f for the section strength checks.", "MPa", "0.85f"),
            Output("strength_resistance", "0.85·A·f, gross-section yielding.", "kN", "N_s", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "equal angle: η = 0.6 + 0.0015·λ",
            "unequal angle, short leg connected: η = 0.5 + 0.0025·λ",
            "unequal angle, long leg connected: η = 0.7",
            "λ ≥ 20, η ≤ 1.0",
            "w/t > 14·ε_k: ρ_e = 1.3 − 0.3·w/(14·t·ε_k)",
            "N_b = η·ρ_e·φ·A·f",
        ),
        assumptions=(
            "η and ρ_e multiply the stability resistance φ·A·f of clause 7.2.1.",
            "ρ_e is 1 when the leg dimensions are not given; the result then carries a note.",
        ),
        limitations=(
            "Does not apply when the chord is also a single angle on the same side of the gusset plate; such "
            "a web member is treated as an ordinary single angle.",
            "The net-section fracture check of clause 7.1.1 also uses the 0.85 factor and is not computed here.",
            "Crossed single-angle diagonals of towers (clause 7.6.2) are not covered.",
            "A gusset plate joining a compression diagonal to the chord should be at least 1/8 of the "
            "diagonal's leg width thick.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2302", "mechanical/G-2304", "mechanical/G-2308"),
        formula=_formula,
    )
)
