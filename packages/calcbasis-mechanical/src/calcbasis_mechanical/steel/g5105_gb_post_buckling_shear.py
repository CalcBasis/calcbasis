"""mechanical/G-5105 — GB 50017 shear resistance of a beam web with post-buckling strength."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5105"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.4.1 expressions (6.4.1-8) to (6.4.1-10), 6.3.3 expressions (6.3.3-8) to (6.3.3-12), 6.4.2",
    note="Shear resistance V_u of an I-section web allowing for post-buckling strength as a function of the "
    "normalized slenderness λ_n,s; elastic buckling stress τ_cr; axial force N_s = V_u − τ_cr·h_w·t_w + F in "
    "intermediate stiffeners and horizontal tension-field force H = (V_u − τ_cr·h_w·t_w)·√(1 + (a/h_0)²) at "
    "the support. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-19.",
)

ETA = {"simply_supported": 1.11, "frame_beam_end": 1.0}


def shear_slenderness(depth: float, thickness: float, spacing: float | None, eta: float, epsilon_k: float) -> float:
    """λ_n,s of (6.3.3-11) and (6.3.3-12); no spacing means h_0/a = 0."""
    ratio = 0.0 if spacing is None else depth / spacing
    if spacing is not None and spacing <= depth:
        factor = math.sqrt(4.0 + 5.34 * ratio**2)
    else:
        factor = math.sqrt(5.34 + 4.0 * ratio**2)
    return depth / thickness / (37.0 * eta * factor) / epsilon_k


def critical_shear_stress(slenderness: float, strength: float) -> float:
    """τ_cr of (6.3.3-8) to (6.3.3-10)."""
    if slenderness <= 0.8:
        return strength
    if slenderness <= 1.2:
        return (1.0 - 0.59 * (slenderness - 0.8)) * strength
    return 1.1 * strength / slenderness**2


def ultimate_shear_factor(slenderness: float) -> float:
    """V_u/(h_w·t_w·f_v) of (6.4.1-8) to (6.4.1-10)."""
    if slenderness <= 0.8:
        return 1.0
    if slenderness <= 1.2:
        return 1.0 - 0.5 * (slenderness - 0.8)
    return 1.0 / slenderness**1.2


def _formula(v, ctx):
    h0, tw, fv = v["web_depth"], v["web_thickness"], v["shear_design_strength"]
    a = v["stiffener_spacing"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    lam = shear_slenderness(h0, tw, a, ETA[v["beam_type"]], eps)
    area = h0 * tw
    vu = ultimate_shear_factor(lam) * area * fv * 1e-3
    tau_cr = critical_shear_stress(lam, fv)
    buckling = tau_cr * area * 1e-3
    if h0 / tw > 250.0:
        ctx.warn(
            "web_too_slender", f"h_0/t_w = {h0 / tw:.0f} exceeds 250, the limit for beams using post-buckling strength."
        )
    out = {
        "ultimate_shear": vu,
        "shear_slenderness": lam,
        "critical_shear_stress": tau_cr,
        "buckling_shear": buckling,
        "stiffener_force": vu - buckling + v["stiffener_load"],
        "steel_grade_factor": eps,
    }
    length = v["anchorage_length"] if v["anchorage_length"] is not None else a
    if length is not None:
        out["horizontal_force"] = (vu - buckling) * math.sqrt(1.0 + (length / h0) ** 2) if lam > 0.8 else 0.0
        if v["end_plate_distance"] is not None:
            out["end_plate_area"] = (
                3.0 * h0 * out["horizontal_force"] * 1e3 / (16.0 * v["end_plate_distance"] * v["design_strength"])
            )
    if v["design_shear"] is not None:
        out["utilization"] = v["design_shear"] / vu
        if out["utilization"] > 1.0:
            ctx.warn("shear_exceeded", f"V/V_u = {out['utilization']:.2f} exceeds 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a beam web with post-buckling strength (GB 50017)",
        version="1.0.0",
        summary=(
            "Shear resistance V_u of the web of a welded I-beam allowing for post-buckling strength, GB 50017 "
            "clause 6.4.1, from the normalized slenderness λ_n,s of clause 6.3.3. Also returns the elastic "
            "buckling stress τ_cr, the axial force for the strut check of an intermediate stiffener and the "
            "horizontal tension-field force on the support stiffener of clause 6.4.2."
        ),
        keywords=(
            "GB 50017 post-buckling shear",
            "web post-buckling strength Vu",
            "tension field GB 50017",
            "normalized web slenderness shear",
            "stiffener axial force tension field",
            "腹板屈曲后强度",
            "受剪承载力 Vu",
            "拉力场水平分力",
            "正则化宽厚比",
            "考虑屈曲后强度的梁",
        ),
        inputs=(
            Param("web_depth", "Depth of the web of the welded I-beam.", unit="mm", symbol="h_0", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength of the web steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "shear_design_strength",
                "Shear design strength f_v of the web steel, for example 125 MPa for Q235 and 175 MPa for Q355 "
                "up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_v",
                **_POS,
            ),
            Param(
                "beam_type",
                "simply_supported (η = 1.11) or frame_beam_end, the region of largest stress at the end of a "
                "frame beam (η = 1).",
                kind="choice",
                choices=tuple(ETA),
            ),
            Param(
                "stiffener_spacing",
                "Spacing of the transverse stiffeners. Leave out for a web with support stiffeners only; "
                "h_0/a is then taken as zero.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param("design_shear", "Design shear force.", unit="kN", symbol="V", required=False, hard_min=0.0),
            Param(
                "stiffener_load",
                "Concentrated compressive load on top of the intermediate stiffener.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="a stiffener without a concentrated load on it",
                hard_min=0.0,
            ),
            Param(
                "anchorage_length",
                "Length a for the horizontal force at the support: the stiffener spacing of the end panel, "
                "or for a web without intermediate stiffeners the distance from the support to the point of "
                "zero shear. Leave out to use stiffener_spacing.",
                unit="mm",
                symbol="a_H",
                required=False,
                **_POS,
            ),
            Param(
                "end_plate_distance",
                "Distance e between the support stiffener and the end plate, for the end detail of Figure 6.4.2.",
                unit="mm",
                symbol="e",
                required=False,
                **_POS,
            ),
            Param(
                "design_strength",
                "Design strength f of the end plate steel; used with end_plate_distance.",
                unit="MPa",
                symbol="f",
                default=215.0,
                default_reason="the value for Q235 up to 16 mm; enter the value for the steel used",
                **_POS,
            ),
        ),
        outputs=(
            Output("ultimate_shear", "Shear resistance of the web with post-buckling strength.", "kN", "V_u"),
            Output("utilization", "Design shear divided by V_u, when given.", "1", "V/V_u"),
            Output(
                "stiffener_force",
                "Axial force for the strut check of an intermediate stiffener.",
                "kN",
                "N_s",
            ),
            Output(
                "horizontal_force",
                "Horizontal component of the tension field on the support stiffener; zero for λ_n,s ≤ 0.8.",
                "kN",
                "H",
            ),
            Output("end_plate_area", "Minimum area of the end plate of Figure 6.4.2.", "mm**2", "A_c"),
            Output("shear_slenderness", "Normalized slenderness of the web in shear.", "1", "λ_n,s", intermediate=True),
            Output(
                "critical_shear_stress", "Critical shear stress of the web panel.", "MPa", "τ_cr", intermediate=True
            ),
            Output("buckling_shear", "Shear at which the web buckles.", "kN", "τ_cr·h_w·t_w", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "λ_n,s ≤ 0.8: V_u = h_w·t_w·f_v",
            "0.8 < λ_n,s ≤ 1.2: V_u = h_w·t_w·f_v·(1 − 0.5·(λ_n,s − 0.8))",
            "λ_n,s > 1.2: V_u = h_w·t_w·f_v/λ_n,s^1.2",
            "a/h_0 ≤ 1: λ_n,s = (h_0/t_w)/(37·η·√(4 + 5.34·(h_0/a)²))/ε_k",
            "a/h_0 > 1: λ_n,s = (h_0/t_w)/(37·η·√(5.34 + 4·(h_0/a)²))/ε_k",
            "τ_cr = f_v (λ_n,s ≤ 0.8); (1 − 0.59·(λ_n,s − 0.8))·f_v (≤ 1.2); 1.1·f_v/λ_n,s² (> 1.2)",
            "N_s = V_u − τ_cr·h_w·t_w + F",
            "H = (V_u − τ_cr·h_w·t_w)·√(1 + (a/h_0)²)",
            "A_c = 3·h_0·H/(16·e·f)",
        ),
        assumptions=(
            "Welded I-section, so the web depth h_w equals the effective depth h_0.",
            "With no intermediate stiffeners h_0/a is taken as zero in the slenderness, as clause 6.4.1 says.",
            "The horizontal force acts on the support stiffener only when λ_n,s of the end panel exceeds 0.8.",
        ),
        limitations=(
            "The clause is for beams under static or indirect dynamic load; it is not used for crane girders.",
            "The interaction of shear with bending is in G-5106.",
            "The strut check of the stiffeners themselves, and the beam-column check of the support stiffener "
            "under H acting h_0/4 below the top of the web, are not carried out here.",
            "For a > 2.5·h_0 and for webs without intermediate stiffeners the standard allows H = 0 when the "
            "panel passes the stability check of clause 6.3.3; that check is not made here.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5106", "mechanical/G-5306", "mechanical/G-3202", "mechanical/G-5101"),
        formula=_formula,
    )
)
