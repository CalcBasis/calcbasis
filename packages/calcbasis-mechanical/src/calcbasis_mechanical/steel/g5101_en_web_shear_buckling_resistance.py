"""mechanical/G-5101 — EN 1993-1-5 shear buckling resistance of a web (contribution from the web)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5101"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="5.1(2), 5.2(1), 5.3(1) and (3), Table 5.1, Annex A.3(1) (2006 edition with corrigendum AC:2009)",
    note="V_bw,Rd = χ_w·f_yw·h_w·t/(√3·γ_M1). χ_w from Table 5.1 with λ_w = h_w/(86.4·t·ε) for stiffeners at "
    "supports only and h_w/(37.4·t·ε·√k_τ) with intermediate transverse stiffeners; k_τ from expression (A.5) "
    "without longitudinal stiffeners. Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18.",
)


def en_shear_factor(depth: float, length: float) -> float:
    """k_τ of expression (A.5) for rigid transverse stiffeners and no longitudinal stiffeners."""
    r = (depth / length) ** 2
    return 5.34 + 4.00 * r if length >= depth else 4.00 + 5.34 * r


def web_factor(slenderness: float, eta: float, rigid_end_post: bool) -> float:
    """χ_w of Table 5.1."""
    if slenderness < 0.83 / eta:
        return eta
    if slenderness < 1.08 or not rigid_end_post:
        return 0.83 / slenderness
    return 1.37 / (0.7 + slenderness)


def _formula(v, ctx):
    hw, t, fy, eta = v["web_depth"], v["web_thickness"], v["yield_strength"], v["eta"]
    a = v["stiffener_spacing"]
    eps = math.sqrt(235.0 / fy)
    if a is None:
        k_tau = 5.34
        lam = hw / (86.4 * t * eps)
        limit = 72.0 * eps / eta
    else:
        k_tau = en_shear_factor(hw, a)
        lam = hw / (37.4 * t * eps * math.sqrt(k_tau))
        limit = 31.0 * eps * math.sqrt(k_tau) / eta
    chi = web_factor(lam, eta, v["end_post"] == "rigid")
    unit = fy * hw * t / (math.sqrt(3.0) * v["gamma_m1"]) * 1e-3
    out = {
        "web_shear_resistance": chi * unit,
        "web_factor": chi,
        "web_slenderness": lam,
        "resistance_limit": eta * unit,
        "depth_to_thickness": hw / t,
        "depth_to_thickness_limit": limit,
        "shear_buckling_factor": k_tau,
        "epsilon": eps,
    }
    if hw / t <= limit:
        ctx.warn(
            "shear_buckling_check_not_required",
            f"h_w/t = {hw / t:.1f} does not exceed {limit:.1f}, so clause 5.1(2) does not require a shear "
            "buckling check; the plastic shear resistance of EN 1993-1-1 clause 6.2.6 applies.",
        )
    if v["design_shear"] is not None:
        out["utilization"] = v["design_shear"] / out["web_shear_resistance"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design shear is {out['utilization']:.2f} times the web contribution to the shear "
                "buckling resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 shear buckling resistance of a web",
        version="1.0.0",
        summary=(
            "Contribution of the web to the shear buckling resistance of a plate girder, V_bw,Rd = "
            "χ_w·f_yw·h_w·t/(√3·γ_M1), to EN 1993-1-5 clauses 5.2 and 5.3. Covers webs with transverse "
            "stiffeners at the supports only or with intermediate transverse stiffeners, and rigid or "
            "non-rigid end posts. Returns the web slenderness, χ_w, the resistance and the h_w/t limit above "
            "which the check is required."
        ),
        keywords=(
            "shear buckling resistance",
            "plate girder web shear",
            "chi w",
            "EN 1993-1-5 shear",
            "rigid end post",
            "non-rigid end post",
            "transverse stiffener spacing",
            "腹板受剪屈曲承载力",
            "欧标腹板抗剪",
            "板梁腹板",
            "端柱",
            "横向加劲肋间距",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param(
                "stiffener_spacing",
                "Distance between rigid transverse stiffeners. Leave out for a web with transverse "
                "stiffeners at the supports only.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "end_post",
                "End support of the girder (figure 5.1). Use rigid also for a panel at an intermediate "
                "support of a continuous girder.",
                kind="choice",
                choices=("rigid", "non_rigid"),
            ),
            Param(
                "eta",
                "Factor η for strain hardening.",
                symbol="η",
                hard_min=1.0,
                hard_max=1.2,
                default=1.2,
                default_reason="the value recommended by EN 1993-1-5 for grades up to S460; 1.0 is recommended "
                "for higher grades and the National Annex may set another",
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
                "design_shear",
                "Design shear force, for the utilization.",
                unit="kN",
                symbol="V_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "web_shear_resistance", "Contribution of the web to the shear buckling resistance.", "kN", "V_bw,Rd"
            ),
            Output("web_factor", "Factor for the contribution of the web.", "1", "χ_w"),
            Output("web_slenderness", "Modified slenderness of the web.", "1", "λ_w"),
            Output("utilization", "Design shear divided by the web contribution, when given.", "1", "V_Ed/V_bw,Rd"),
            Output(
                "resistance_limit", "Upper limit of the total shear resistance, η·f_yw·h_w·t/(√3·γ_M1).", "kN", "V_max"
            ),
            Output("depth_to_thickness", "Web depth divided by thickness.", "1", "h_w/t", intermediate=True),
            Output(
                "depth_to_thickness_limit",
                "Value of h_w/t above which shear buckling has to be checked.",
                "1",
                "(h_w/t)_lim",
                intermediate=True,
            ),
            Output("shear_buckling_factor", "Shear buckling coefficient.", "1", "k_τ", intermediate=True),
            Output("epsilon", "Material factor √(235/f_yw).", "1", "ε", intermediate=True),
        ),
        formulas=(
            "V_bw,Rd = χ_w·f_yw·h_w·t/(√3·γ_M1)",
            "λ_w = h_w/(86.4·t·ε)",
            "λ_w = h_w/(37.4·t·ε·√k_τ)",
            "k_τ = 5.34 + 4.00·(h_w/a)²",
            "k_τ = 4.00 + 5.34·(h_w/a)²",
            "ε = √(235/f_yw)",
        ),
        assumptions=(
            "The first expression for λ_w is for transverse stiffeners at the supports only, the second for "
            "intermediate transverse stiffeners. The first expression for k_τ applies when a/h_w ≥ 1 and the "
            "second when a/h_w < 1.",
            "χ_w from Table 5.1: η for λ_w < 0.83/η; 0.83/λ_w for 0.83/η ≤ λ_w < 1.08; for λ_w ≥ 1.08, "
            "1.37/(0.7 + λ_w) with a rigid end post and 0.83/λ_w with a non-rigid end post.",
            "Shear buckling has to be checked when h_w/t exceeds 72·ε/η without intermediate stiffeners or "
            "31·ε·√k_τ/η with them (clause 5.1(2)).",
            "The transverse stiffeners are rigid and the panel is rectangular, of uniform section and without "
            "large openings.",
        ),
        limitations=(
            "Only the contribution of the web is given. The contribution of the flanges V_bf,Rd of clause 5.4 "
            "is left out, which is on the safe side; the total may not exceed the resistance limit returned.",
            "Longitudinal stiffeners, non-rigid intermediate stiffeners, the design of the stiffeners and "
            "end posts (section 9) and the interaction with bending (clause 7.1) are not covered.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5002", "mechanical/G-3406", "mechanical/G-3408", "mechanical/G-3402"),
        formula=_formula,
    )
)
