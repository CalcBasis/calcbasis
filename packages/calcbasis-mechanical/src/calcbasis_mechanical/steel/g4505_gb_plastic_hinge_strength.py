"""mechanical/G-4505 — GB 50017 strength at a plastic hinge and slenderness limit for plastic design."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4505"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="10.3.2, 10.3.4, expressions (10.3.2) and (10.3.4-1) to (10.3.4-6); 10.4.1",
    note="At a plastic hinge: V ≤ h_w·t_w·f_v; N ≤ 0.6·A_n·f; with N/(A_n·f) ≤ 0.15 the moment is limited to "
    "0.9·W_npx·f in plastic design and to γ_x·W_x·f in moment redistribution design; above 0.15 to "
    "1.05·(1 − N/(A_n·f))·W_npx·f and 1.15·(1 − N/(A_n·f))·γ_x·W_x·f. With V above 0.5·h_w·t_w·f_v the web "
    "strength used for the bending resistance may be taken as (1 − ρ)·f with ρ = [2V/(h_w·t_w·f_v) − 1]². "
    "Compression members: slenderness not above 130·ε_k. Method cited; text not reproduced. Checked against "
    "a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

METHODS = ("plastic_design", "moment_redistribution")


def moment_capacity(method: str, ratio: float, modulus_strength: float) -> float:
    """Moment limit; `modulus_strength` is W_npx·f (plastic design) or γ_x·W_x·f (redistribution)."""
    if ratio <= 0.15:
        return (0.9 if method == "plastic_design" else 1.0) * modulus_strength
    return (1.05 if method == "plastic_design" else 1.15) * (1.0 - ratio) * modulus_strength


def web_reduction(shear_ratio: float) -> float:
    """ρ of (10.3.4-6) for V/(h_w·t_w·f_v) above 0.5; zero at or below 0.5."""
    return (2.0 * shear_ratio - 1.0) ** 2 if shear_ratio > 0.5 else 0.0


def _formula(v, ctx):
    method = v["design_method"]
    f = v["design_strength"]
    if method == "plastic_design":
        if v["plastic_modulus"] is None:
            raise CalcError(
                "invalid_value",
                "Plastic design needs the plastic net section modulus.",
                hint="Enter plastic_modulus (W_npx).",
            )
        base = v["plastic_modulus"] * f
    else:
        if v["section_modulus"] is None or v["plasticity_factor"] is None:
            raise CalcError(
                "invalid_value",
                "Moment redistribution design needs the elastic section modulus and the plasticity factor.",
                hint="Enter section_modulus (W_x) and plasticity_factor (γ_x).",
            )
        base = v["plasticity_factor"] * v["section_modulus"] * f
    ratio = v["axial_force"] * 1e3 / (v["net_area"] * f)
    capacity = moment_capacity(method, ratio, base) * 1e-6
    out = {
        "axial_ratio": ratio,
        "axial_utilisation": ratio / 0.6,
        "moment_capacity": capacity,
        "moment_utilisation": abs(v["moment_x"]) / capacity if capacity > 0.0 else float("inf"),
    }
    if ratio > 0.6:
        ctx.warn("axial_limit_exceeded", "N exceeds 0.6·A_n·f: a plastic hinge is not allowed at this section.")
    shear_inputs = [v[n] is not None for n in ("shear_force", "web_depth", "web_thickness", "shear_strength")]
    if any(shear_inputs):
        if not all(shear_inputs):
            raise CalcError(
                "invalid_value",
                "The shear check data are incomplete.",
                hint="Enter shear_force, web_depth, web_thickness and shear_strength together.",
            )
        shear_capacity = v["web_depth"] * v["web_thickness"] * v["shear_strength"] * 1e-3
        shear_ratio = abs(v["shear_force"]) / shear_capacity
        out["shear_capacity"] = shear_capacity
        out["shear_utilisation"] = shear_ratio
        rho = web_reduction(shear_ratio)
        out["web_reduction"] = rho
        out["reduced_web_strength"] = (1.0 - rho) * f if shear_ratio <= 1.0 else 0.0
        if 0.5 < shear_ratio <= 1.0:
            ctx.warn(
                "high_shear",
                "V exceeds half the web shear resistance: the moment capacity given here does not include the "
                "reduced web strength (1 − ρ)·f. Enter a section modulus worked out with that web strength.",
            )
    slender_inputs = [v[n] is not None for n in ("slenderness", "yield_strength")]
    if any(slender_inputs):
        if not all(slender_inputs):
            raise CalcError(
                "invalid_value",
                "The slenderness check data are incomplete.",
                hint="Enter slenderness and yield_strength together.",
            )
        limit = 130.0 * math.sqrt(235.0 / v["yield_strength"])
        out["slenderness_limit"] = limit
        out["slenderness_utilisation"] = v["slenderness"] / limit
    if max(out[k] for k in out if k.endswith("_utilisation")) > 1.0:
        ctx.warn("check_fails", "At least one check exceeds 1.0.")
    return out


def _opt(name, description, unit=None, symbol=None, **kw):
    extra = {"unit": unit} if unit is not None else {}
    return Param(name, description, symbol=symbol, required=False, **extra, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Plastic hinge strength and slenderness limit (GB 50017)",
        version="1.0.0",
        summary=(
            "Strength checks at a plastic hinge per GB 50017 clauses 10.3.2 and 10.3.4 for plastic design and "
            "moment redistribution design: axial force limit, moment capacity reduced for axial force, web "
            "shear, the web strength reduction at high shear, and the slenderness limit of clause 10.4.1."
        ),
        keywords=(
            "GB 50017 plastic hinge strength",
            "plastic design moment capacity axial force",
            "web shear plastic hinge reduction",
            "slenderness limit plastic design 130",
            "塑性铰部位强度",
            "塑性设计 构件承载力",
            "塑性设计 容许长细比",
            "弯矩调幅 塑性铰 压弯",
        ),
        inputs=(
            Param("design_method", "Plastic design or moment redistribution design.", kind="choice", choices=METHODS),
            Param("moment_x", "Design moment at the hinge.", unit="kN*m", symbol="M_x"),
            Param(
                "axial_force",
                "Design compression at the hinge; zero for a beam.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="A beam hinge carries no axial force.",
                hard_min=0.0,
            ),
            Param("net_area", "Net area of the section.", unit="mm**2", symbol="A_n", **_POS),
            Param("design_strength", "Design strength of the steel in bending.", unit="MPa", symbol="f", **_POS),
            _opt(
                "plastic_modulus", "Plastic net section modulus about x, for plastic design.", "mm**3", "W_npx", **_POS
            ),
            _opt(
                "section_modulus", "Elastic section modulus about x, for redistribution design.", "mm**3", "W_x", **_POS
            ),
            _opt(
                "plasticity_factor",
                "Plasticity development factor of the section.",
                None,
                "γ_x",
                hard_min=1.0,
                hard_max=1.2,
            ),
            _opt("shear_force", "Design shear at the hinge.", "kN", "V"),
            _opt("web_depth", "Depth of the web.", "mm", "h_w", **_POS),
            _opt("web_thickness", "Thickness of the web.", "mm", "t_w", **_POS),
            _opt("shear_strength", "Design shear strength of the steel.", "MPa", "f_v", **_POS),
            _opt("slenderness", "Slenderness of the compression member.", None, "λ", **_POS),
            _opt("yield_strength", "Nominal yield strength, for ε_k.", "MPa", "f_y", **_POS),
        ),
        outputs=(
            Output("moment_capacity", "Moment limit at the hinge.", "kN*m", "M_u"),
            Output("moment_utilisation", "M_x divided by the moment limit.", "1", "M_x/M_u"),
            Output("axial_utilisation", "N divided by 0.6·A_n·f.", "1", "N/(0.6A_nf)"),
            Output("shear_capacity", "Web shear limit h_w·t_w·f_v.", "kN", "V_u"),
            Output("shear_utilisation", "V divided by the shear limit.", "1", "V/V_u"),
            Output("web_reduction", "Reduction factor of the web strength at high shear.", "1", "ρ"),
            Output("reduced_web_strength", "Web strength (1 − ρ)·f for the bending resistance.", "MPa", "f_w"),
            Output("slenderness_limit", "Slenderness limit 130·ε_k.", "1", "[λ]"),
            Output("slenderness_utilisation", "λ divided by its limit.", "1", "λ/[λ]"),
            Output("axial_ratio", "N/(A_n·f).", "1", "n", intermediate=True),
        ),
        formulas=(
            "N ≤ 0.6·A_n·f, n = N/(A_n·f)",
            "n ≤ 0.15: M_u = 0.9·W_npx·f (plastic design), M_u = γ_x·W_x·f (redistribution)",
            "n > 0.15: M_u = 1.05·(1 − n)·W_npx·f, M_u = 1.15·(1 − n)·γ_x·W_x·f",
            "V ≤ V_u = h_w·t_w·f_v",
            "V > 0.5·V_u: f_w = (1 − ρ)·f, ρ = (2V/V_u − 1)²",
            "λ ≤ 130·ε_k, ε_k = √(235/f_y)",
        ),
        assumptions=("The hinge section is bent about one axis only, as clause 10.1.2 requires.",),
        limitations=(
            "The moment capacity uses the section moduli as entered. At high shear the standard lets the web "
            "strength be reduced to (1 − ρ)·f; work out the modulus with that web strength and enter it.",
            "Sections away from hinges are checked by the ordinary rules of chapters 6 and 8.",
            "The section at a rotating hinge must be class S1 (clause 10.1.5).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4504", "mechanical/G-4408", "mechanical/G-1405", "mechanical/G-4501"),
        formula=_formula,
    )
)
