"""mechanical/G-6206 — GB 50017 stability of a truss gusset plate under a compression diagonal."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import stability_factor
from .g6204_gb_gusset_slenderness_limits import LIMITS, epsilon_k

CALC_ID = "mechanical/G-6206"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.2.3; Annex G, G.0.1 and G.0.2, expressions (G.0.2-1) to (G.0.2-3); Annex D, class b",
    note="The gusset buckles along the fold line B-A-C-D. The diagonal force N is shared between the three "
    "zones in proportion to the projections b_1, b_2, b_3 of the fold segments on the effective length "
    "line. Zone BA: b_1/Σb·N·sinθ_1 ≤ l_1·t·φ_1·f. Zone AC: b_2/Σb·N ≤ l_2·t·φ_2·f. Zone CD: "
    "b_3/Σb·N·cosθ_1 ≤ l_3·t·φ_3·f. l_i are the fold segment lengths; φ_i are class b stability factors "
    "for λ_i = 2.77·(centre line length of the zone)/t, the centre line of zone AC being c. By clause "
    "12.2.3 a gusset without a vertical web member and with c/t ≤ 10·ε_k may take 0.8·b_e·t·f. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)

ZONE_INPUTS = (
    "diagonal_angle",
    "fold_length_1",
    "projection_1",
    "strip_length_1",
    "fold_length_2",
    "projection_2",
    "fold_length_3",
    "projection_3",
    "strip_length_3",
)
_TOL = 1.0 + 1e-9


def zone_factor(strip_length: float, thickness: float, yield_strength: float, modulus: float) -> tuple[float, float]:
    """(λ, φ) of a compressed zone whose centre line is `strip_length` long."""
    slenderness = 2.77 * strip_length / thickness
    normalised = slenderness / math.pi * math.sqrt(yield_strength / modulus)
    return slenderness, stability_factor(normalised, "b")


def _formula(v, ctx):
    kind = v["gusset_type"]
    force = v["force"] * 1e3
    t, f, fy = v["thickness"], v["design_strength"], v["yield_strength"]
    c = v["clear_distance"]
    eps = epsilon_k(fy)
    simple, upper = (k * eps for k in LIMITS[kind])
    out = {"slenderness": c / t, "simple_limit": simple, "upper_limit": upper}
    if out["slenderness"] > upper * _TOL:
        ctx.warn("slenderness_limit_exceeded", "c/t is above the largest value allowed; thicken the plate.")
    given = [v[n] is not None for n in ZONE_INPUTS]
    if any(given) and not all(given):
        missing = ZONE_INPUTS[given.index(False)]
        raise CalcError(
            "invalid_value",
            f"The zone data are incomplete: {missing} is missing.",
            hint="Enter the diagonal angle, the fold length and projection of all three zones and the strip "
            "lengths of zones 1 and 3.",
        )
    below = out["slenderness"] <= simple * _TOL
    if kind == "without_vertical" and below and v["effective_width"] is not None:
        capacity = 0.8 * v["effective_width"] * t * f
    elif all(given):
        theta = math.radians(v["diagonal_angle"])
        total = v["projection_1"] + v["projection_2"] + v["projection_3"]
        zones = (
            (1, v["projection_1"], math.sin(theta), v["fold_length_1"], v["strip_length_1"]),
            (2, v["projection_2"], 1.0, v["fold_length_2"], c),
            (3, v["projection_3"], math.cos(theta), v["fold_length_3"], v["strip_length_3"]),
        )
        worst = 0.0
        for i, b, trig, fold, strip in zones:
            lam, phi = zone_factor(strip, t, fy, v["elastic_modulus"])
            demand = b / total * force * trig
            out[f"zone_slenderness_{i}"] = lam
            out[f"stability_factor_{i}"] = phi
            out[f"zone_utilisation_{i}"] = demand / (fold * t * phi * f)
            worst = max(worst, out[f"zone_utilisation_{i}"])
        capacity = force / worst
    elif below and kind == "with_vertical":
        ctx.warn("stability_check_not_needed", "c/t is within 15·ε_k: clause 12.2.3 asks for no stability check.")
        return out
    elif below:
        raise CalcError(
            "invalid_value",
            "The effective width is missing.",
            hint="Enter effective_width for the simple capacity 0.8·b_e·t·f, or the zone data for Annex G.",
        )
    else:
        raise CalcError(
            "invalid_value",
            "c/t is above the simple limit, so the Annex G zone data are needed.",
            hint="Enter the fold lengths, projections and strip lengths of the three zones.",
        )
    out["capacity"] = capacity * 1e-3
    out["utilisation"] = force / capacity
    if out["utilisation"] > 1.0:
        ctx.warn("check_fails", "The diagonal force exceeds the stability capacity of the gusset plate.")
    return out


def _opt(name, description, symbol):
    return Param(name, description, unit="mm", symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Truss gusset plate stability under a compression diagonal (GB 50017)",
        version="1.0.0",
        summary=(
            "Stability of a truss gusset plate under the compression of a diagonal per GB 50017 clause 12.2.3 "
            "and Annex G: the three-zone fold line check with class b stability factors, or the simple "
            "capacity 0.8·b_e·t·f for a stocky gusset without a vertical member."
        ),
        keywords=(
            "GB 50017 gusset plate stability Annex G",
            "truss gusset buckling compression diagonal",
            "gusset plate fold line three zones",
            "gusset plate compression capacity",
            "节点板稳定",
            "桁架节点板 斜腹杆压力",
            "附录G 节点板",
            "节点板 屈折线",
        ),
        inputs=(
            Param(
                "gusset_type",
                "Gusset with a vertical web member attached, or without one.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param("force", "Design compression in the diagonal.", unit="kN", symbol="N", **_POS),
            Param("thickness", "Gusset plate thickness.", unit="mm", symbol="t", **_POS),
            Param("design_strength", "Design strength of the gusset steel.", unit="MPa", symbol="f", **_POS),
            Param("yield_strength", "Yield strength of the gusset steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "clear_distance",
                "Clear distance c along the diagonal from the middle of the end of its connected leg to the "
                "chord; also the centre line length of zone AC.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param(
                "diagonal_angle",
                "Angle θ_1 between the compression diagonal and the chord.",
                unit="deg",
                symbol="θ_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            _opt("fold_length_1", "Length of fold segment BA.", "l_1"),
            _opt("projection_1", "Projection of BA on the effective length line (WA).", "b_1"),
            _opt("strip_length_1", "Centre line length of zone BA (QR).", "m_1"),
            _opt("fold_length_2", "Length of fold segment AC.", "l_2"),
            _opt("projection_2", "Projection of AC on the effective length line (AC).", "b_2"),
            _opt("fold_length_3", "Length of fold segment CD.", "l_3"),
            _opt("projection_3", "Projection of CD on the effective length line (CZ).", "b_3"),
            _opt("strip_length_3", "Centre line length of zone CD (UV).", "m_3"),
            _opt(
                "effective_width",
                "Effective width b_e of the gusset, used for a gusset without a vertical when c/t ≤ 10·ε_k.",
                "b_e",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value of Table 4.4.8 of GB 50017-2017.",
                **_POS,
            ),
        ),
        outputs=(
            Output("capacity", "Largest diagonal compression the gusset can carry.", "kN", "N_max"),
            Output("utilisation", "N divided by the capacity.", "1", "N/N_max"),
            Output("zone_utilisation_1", "Utilisation of zone BA.", "1", "u_1"),
            Output("zone_utilisation_2", "Utilisation of zone AC.", "1", "u_2"),
            Output("zone_utilisation_3", "Utilisation of zone CD.", "1", "u_3"),
            Output("slenderness", "c/t.", "1", "c/t"),
            Output("simple_limit", "c/t up to which Annex G is not needed.", "1", "k_1·ε_k"),
            Output("upper_limit", "Largest c/t allowed.", "1", "k_2·ε_k"),
            Output("zone_slenderness_1", "λ_1 = 2.77·m_1/t.", "1", "λ_1", intermediate=True),
            Output("zone_slenderness_2", "λ_2 = 2.77·c/t.", "1", "λ_2", intermediate=True),
            Output("zone_slenderness_3", "λ_3 = 2.77·m_3/t.", "1", "λ_3", intermediate=True),
            Output("stability_factor_1", "Class b stability factor of zone BA.", "1", "φ_1", intermediate=True),
            Output("stability_factor_2", "Class b stability factor of zone AC.", "1", "φ_2", intermediate=True),
            Output("stability_factor_3", "Class b stability factor of zone CD.", "1", "φ_3", intermediate=True),
        ),
        formulas=(
            "BA: b_1/(b_1 + b_2 + b_3)·N·sinθ_1 ≤ l_1·t·φ_1·f",
            "AC: b_2/(b_1 + b_2 + b_3)·N ≤ l_2·t·φ_2·f",
            "CD: b_3/(b_1 + b_2 + b_3)·N·cosθ_1 ≤ l_3·t·φ_3·f",
            "λ_1 = 2.77·m_1/t, λ_2 = 2.77·c/t, λ_3 = 2.77·m_3/t; φ_i from class b",
            "without a vertical, c/t ≤ 10·ε_k: N ≤ 0.8·b_e·t·f",
        ),
        assumptions=(
            "The fold line and the zone lengths are measured from the joint drawing as in Figure G.0.1.",
            "When the simple capacity applies and the effective width is entered, it is used in place of Annex G.",
        ),
        limitations=(
            "A gusset without a vertical whose stiffened free edge is longer than 60·ε_k·t (G.0.3) is not "
            "covered: the public copy of the text does not show clearly which zones that clause checks.",
            "The stability factor for λ_n ≤ 0.215 follows G-2302, see its source note.",
            "The angle and free edge rules of clause 12.2.4 are checked in G-6204.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6204", "mechanical/G-6205", "mechanical/G-2302"),
        formula=_formula,
    )
)
