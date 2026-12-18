"""mechanical/G-3205 — overall stability factor φb of I-section beams, GB 50017 appendix C.0.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3205"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.2.2 and appendix C, C.0.1",
    note="Overall stability factor of simply supported welded I-section and rolled H-section beams of uniform "
    "section, φ_b = β_b·(4320/λ_y²)·(A·h/W_x)·[√(1 + (λ_y·t_1/(4.4·h))²) + η_b]·ε_k², replaced by "
    "φ_b' = 1.07 − 0.282/φ_b ≤ 1.0 when φ_b > 0.6, and the check M_x/(φ_b·W_x·f) ≤ 1. Method cited; text not "
    "reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18. The copy read prints the last factor of C.0.1-1 as ε_k; this "
    "calculation uses ε_k² = 235/f_y, as the note to table C.0.2 and formulae C.0.3 and C.0.5 of the same appendix "
    "do and as an elastic critical moment that does not depend on the yield strength requires. The two agree for "
    "Q235; for higher grades ε_k² gives the lower φ_b.",
)


def phi_b(beta_b: float, lam_y: float, area: float, h: float, wx: float, t1: float, eta_b: float, fy: float) -> float:
    return (
        beta_b
        * 4320.0
        / lam_y**2
        * area
        * h
        / wx
        * (math.sqrt(1.0 + (lam_y * t1 / (4.4 * h)) ** 2) + eta_b)
        * 235.0
        / fy
    )


def _formula(v, ctx):
    moment, f = v["moment_x"], v["design_strength"]
    if (moment is None) != (f is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: moment_x and design_strength go together for the stability check; one was given "
            "without the other.",
            hint="Give both for the check, or neither for the factor alone.",
        )
    elastic = phi_b(
        v["beta_b"],
        v["slenderness_y"],
        v["area"],
        v["depth"],
        v["section_modulus_x"],
        v["flange_thickness"],
        v["eta_b"],
        v["yield_strength"],
    )
    if elastic <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the formula gives φ_b = {elastic:.3f}, which is not "
            "positive. No result is returned.",
            hint="Check eta_b; it is negative only for sections with the larger flange in tension.",
        )
    used = min(1.0, 1.07 - 0.282 / elastic) if elastic > 0.6 else elastic
    out = {"stability_factor": used, "stability_factor_elastic": elastic}
    if moment is not None:
        out["utilization"] = moment * 1.0e6 / (used * v["section_modulus_x"] * f)
        if out["utilization"] > 1.0:
            ctx.warn("stability_exceeded", f"The overall stability check fails: utilization {out['utilization']:.2f}.")
    return out


def _positive(name: str, description: str, unit: str | None, symbol: str) -> Param:
    extra = {} if unit is None else {"unit": unit}
    return Param(name, description, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Overall stability factor φb of I-section beams (GB 50017 appendix C)",
        version="1.0.0",
        summary=(
            "Overall (lateral-torsional) stability factor φ_b of a simply supported welded I-section or rolled "
            "H-section beam of uniform section by GB 50017 appendix C.0.1, from the slenderness about the weak "
            "axis, the section, the equivalent moment factor β_b and the asymmetry factor η_b. A value above "
            "0.6 is replaced by φ_b' = 1.07 − 0.282/φ_b, at most 1.0, to allow for inelastic buckling. With "
            "the moment and the design strength it also returns the check M_x/(φ_b·W_x·f) of clause 6.2.2."
        ),
        keywords=(
            "GB 50017",
            "appendix C",
            "overall stability factor",
            "phi b",
            "beam lateral-torsional buckling",
            "beta b",
            "国标",
            "梁整体稳定",
            "整体稳定系数",
            "φb",
            "侧扭屈曲",
            "等效弯矩系数",
            "受弯构件稳定",
        ),
        inputs=(
            Param(
                "beta_b",
                "Equivalent moment factor β_b from table C.0.1, by load type, point of load application, lateral "
                "supports in the span and ξ = l_1·t_1/(b_1·h). For example 1.15 for one lateral support at "
                "midspan under uniform load on the top flange, 1.20 with two or more equally spaced supports "
                "and load on the top flange. No default: it depends on the loading.",
                symbol="β_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.6,
                soft_max=2.3,
                range_reason="Values of table C.0.1 lie between about 0.69 and 2.23.",
            ),
            _positive(
                "slenderness_y",
                "λ_y = l_1/i_y: distance between lateral supports of the compression flange over the radius of "
                "gyration about the weak axis.",
                None,
                "λ_y",
            ),
            _positive("area", "Gross cross-sectional area.", "mm**2", "A"),
            _positive("depth", "Overall depth of the section.", "mm", "h"),
            _positive(
                "section_modulus_x",
                "Gross section modulus about the strong axis for the compression flange.",
                "mm**3",
                "W_x",
            ),
            _positive("flange_thickness", "Thickness of the compression flange.", "mm", "t_1"),
            Param(
                "yield_strength",
                "Nominal yield strength of the steel grade, for example 235 MPa for Q235 and 355 MPa for Q355. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=500.0,
                range_reason="GB 50017 covers grades Q235 to Q460.",
            ),
            Param(
                "eta_b",
                "Asymmetry factor η_b: 0 for doubly symmetric sections; 0.8·(2·α_b − 1) with the larger flange "
                "in compression and 2·α_b − 1 with the larger flange in tension, α_b = I_1/(I_1 + I_2).",
                symbol="η_b",
                default=0.0,
                default_reason="doubly symmetric section",
                hard_min=-1.0,
                hard_max=0.8,
            ),
            Param(
                "moment_x",
                "Largest design bending moment about the strong axis. Optional, with design_strength.",
                unit="kN*m",
                symbol="M_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel in bending. Needed with moment_x.",
                unit="MPa",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stability_factor", "Factor to use: φ_b, or φ_b' when φ_b > 0.6.", "1", "φ_b"),
            Output("stability_factor_elastic", "φ_b from the formula before the inelastic correction.", "1"),
            Output("utilization", "M_x/(φ_b·W_x·f) (when the moment is given).", "1"),
        ),
        formulas=(
            "φ_b = β_b·(4320/λ_y²)·(A·h/W_x)·(√(1 + (λ_y·t_1/(4.4·h))²) + η_b)·ε_k²",
            "ε_k² = 235/f_y",
            "φ_b > 0.6:   φ_b' = 1.07 − 0.282/φ_b ≤ 1.0",
            "M_x/(φ_b·W_x·f) ≤ 1.0",
        ),
        assumptions=(
            "Simply supported beam of uniform welded I or rolled H section, with the supports restrained against twist.",
        ),
        limitations=(
            "β_b is taken from table C.0.1 by the user; rolled ordinary I beams, channels and cantilevers use "
            "other parts of appendix C.",
            "The check is for bending about the strong axis only.",
            "The steel grade enters as ε_k² = 235/f_y. The public copy of the standard that was read prints ε_k in "
            "formula C.0.1-1; for grades above Q235 that reading gives a higher φ_b than this calculation.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3201", "mechanical/G-1405", "mechanical/G-3104", "mechanical/G-3001"),
        formula=_formula,
    )
)
