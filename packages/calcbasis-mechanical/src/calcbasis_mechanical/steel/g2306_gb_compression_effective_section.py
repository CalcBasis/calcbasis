"""mechanical/G-2306 — GB 50017 effective section of axially compressed members with slender plates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2306"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.3.3 and 7.3.4, expressions (7.3.3-1) to (7.3.3-4) and (7.3.4-1) to (7.3.4-7)",
    note="Post-buckling strength of axially compressed members whose plates exceed the limits of clause 7.3.1: "
    "effective section factor ρ of box walls and H-section webs, ρ = (1 − 0.19/λ_n,p)/λ_n,p with "
    "λ_n,p = (b/t)/(56.2·ε_k) above b/t = 42·ε_k and the lower bound (29·ε_k + 0.25·λ)·t/b when λ > 52·ε_k; of "
    "single-angle legs, ρ = (1 − 0.1/λ_n,p)/λ_n,p with λ_n,p = (w/t)/(16.8·ε_k) above w/t = 15·ε_k and the "
    "lower bound (5·ε_k + 0.13·λ)·t/w when λ > 80·ε_k; effective area Σρ_i·A_i and the checks N/A_ne ≤ f and "
    "N/(φ·A_e·f) ≤ 1. The gross areas of the H and box sections are built here from the plate sizes "
    "entered, and ρ is not taken above 1. Method cited; text not reproduced. Checked against a public "
    "online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TYPES = ("h_section", "box", "single_angle")


def wall_factor(ratio: float, slenderness: float, eps: float) -> float:
    """ρ of a box wall or H-section web, (7.3.4-1) to (7.3.4-4)."""
    if ratio <= 42.0 * eps:
        return 1.0
    lam_p = ratio / (56.2 * eps)
    rho = (1.0 - 0.19 / lam_p) / lam_p
    if slenderness > 52.0 * eps:
        rho = max(rho, (29.0 * eps + 0.25 * slenderness) / ratio)
    return min(rho, 1.0)


def angle_factor(ratio: float, slenderness: float, eps: float) -> float:
    """ρ of a single-angle leg, (7.3.4-5) to (7.3.4-7)."""
    if ratio <= 15.0 * eps:
        return 1.0
    lam_p = ratio / (16.8 * eps)
    rho = (1.0 - 0.1 / lam_p) / lam_p
    if slenderness > 80.0 * eps:
        rho = max(rho, (5.0 * eps + 0.13 * slenderness) / ratio)
    return min(rho, 1.0)


def _need(v, names, kind):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "invalid_value",
            f"A {kind.replace('_', ' ')} needs: {', '.join(missing)}.",
            hint=f"Enter {' and '.join(missing)}.",
        )


def _formula(v, ctx):
    kind, lam = v["section_type"], v["member_slenderness"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    out = {"steel_grade_factor": eps}
    if kind == "h_section":
        _need(v, ["web_depth", "web_thickness", "flange_width", "flange_thickness"], kind)
        web = v["web_depth"] * v["web_thickness"]
        flanges = 2.0 * v["flange_width"] * v["flange_thickness"]
        rho = wall_factor(v["web_depth"] / v["web_thickness"], lam, eps)
        gross, effective = flanges + web, flanges + rho * web
        out["effective_factor"] = rho
    elif kind == "box":
        _need(v, ["web_depth", "web_thickness", "flange_width", "flange_thickness"], kind)
        webs = 2.0 * v["web_depth"] * v["web_thickness"]
        flanges = 2.0 * v["flange_width"] * v["flange_thickness"]
        corners = 4.0 * v["web_thickness"] * v["flange_thickness"]
        rho = wall_factor(v["web_depth"] / v["web_thickness"], lam, eps)
        rho_2 = wall_factor(v["flange_width"] / v["flange_thickness"], lam, eps)
        gross, effective = webs + flanges + corners, rho * webs + rho_2 * flanges + corners
        out["effective_factor"] = rho
        out["effective_factor_flange"] = rho_2
    else:
        _need(v, ["leg_flat_width", "leg_thickness", "gross_area"], kind)
        rho = angle_factor(v["leg_flat_width"] / v["leg_thickness"], lam, eps)
        gross, effective = v["gross_area"], rho * v["gross_area"]
        out["effective_factor"] = rho
    out["gross_area"] = gross
    out["effective_area"] = effective
    out["area_ratio"] = effective / gross
    if effective == gross:
        ctx.warn("fully_effective", "Every plate is within its limit; the whole section is effective.")
    force, strength, phi = v["axial_force"], v["design_strength"], v["stability_factor"]
    if force is not None:
        _need(v, ["design_strength"], "check")
        out["strength_utilization"] = force * 1e3 / (effective * strength)
        if phi is not None:
            out["stability_utilization"] = force * 1e3 / (phi * effective * strength)
            if out["stability_utilization"] > 1.0:
                ctx.warn("stability_exceeded", "N/(φ·A_e·f) exceeds 1.")
        if out["strength_utilization"] > 1.0:
            ctx.warn("strength_exceeded", "N/A_ne exceeds f.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective section of compression members with slender plates (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective section factor ρ and effective area of an axially compressed H-section, box or single "
            "angle whose plates exceed the width-to-thickness limits, using post-buckling strength as in "
            "GB 50017 clauses 7.3.3 and 7.3.4, with the strength and stability checks on the effective area."
        ),
        keywords=(
            "GB 50017 effective section factor",
            "post-buckling strength compression member",
            "slender web column effective area",
            "thin-walled box column",
            "有效截面系数",
            "屈曲后强度",
            "轴心受压构件有效截面",
            "宽厚比超限",
            "箱形截面壁板",
        ),
        inputs=(
            Param("section_type", "h_section, box or single_angle.", kind="choice", choices=TYPES),
            Param(
                "member_slenderness",
                "The larger slenderness of the member; for an angle, about its non-symmetric principal axis.",
                symbol="λ",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "web_depth",
                "Clear depth of the H-section web, or clear width of the two box walls taken as webs.",
                unit="mm",
                symbol="h_0",
                required=False,
                **_POS,
            ),
            Param(
                "web_thickness",
                "Thickness of the web or of those two box walls.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "flange_width",
                "Full width of one H-section flange, or clear width of the other two box walls.",
                unit="mm",
                symbol="b_f",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Thickness of the flanges or of the other two box walls.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "leg_flat_width",
                "Flat width w of the angle leg (b − 2t for a quick check).",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param("leg_thickness", "Angle leg thickness.", unit="mm", symbol="t", required=False, **_POS),
            Param("gross_area", "Gross area of the angle.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "axial_force",
                "Design axial compression, to run the checks.",
                unit="kN",
                symbol="N",
                required=False,
                **_POS,
            ),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", required=False, **_POS),
            Param(
                "stability_factor",
                "Stability factor φ of the member, found for the gross section (G-2302).",
                symbol="φ",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_area", "Effective area of the section.", "mm**2", "A_e"),
            Output(
                "effective_factor",
                "ρ of the H-section web, of the box walls entered as webs, or of the angle legs.",
                "1",
                "ρ",
            ),
            Output("effective_factor_flange", "ρ of the box walls entered as flanges.", "1", "ρ_f"),
            Output("stability_utilization", "N/(φ·A_e·f), when N, f and φ are given.", "1", "η_stab"),
            Output("strength_utilization", "N/(A_e·f), when N and f are given.", "1", "η_str"),
            Output("gross_area", "Gross area.", "mm**2", "A", intermediate=True),
            Output("area_ratio", "A_e/A.", "1", "A_e/A", intermediate=True),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "box wall or H web: ρ = 1 for b/t ≤ 42·ε_k; otherwise ρ = (1 − 0.19/λ_n,p)/λ_n,p, λ_n,p = (b/t)/(56.2·ε_k)",
            "when λ > 52·ε_k: ρ ≥ (29·ε_k + 0.25·λ)·t/b",
            "single angle, w/t > 15·ε_k: ρ = (1 − 0.1/λ_n,p)/λ_n,p, λ_n,p = (w/t)/(16.8·ε_k)",
            "when λ > 80·ε_k: ρ ≥ (5·ε_k + 0.13·λ)·t/w",
            "A_e = Σρ_i·A_i",
            "N/A_ne ≤ f and N/(φ·A_e·f) ≤ 1",
        ),
        assumptions=(
            "H-section flanges are taken as fully effective: clause 7.3.4 gives ρ only for webs, box walls and "
            "single angles, so the flange outstands must meet clause 7.3.1 (G-1406).",
            "H-section area = two flanges + web; box area = four walls on their clear widths + four corner "
            "areas t_w·t_f, the corners fully effective.",
            "No bolt holes: the net effective area equals the effective area.",
            "ρ is capped at 1 where the lower bound for slender members would exceed it.",
        ),
        limitations=(
            "φ is not computed here; the standard allows it to be based on the gross section.",
            "Plates may instead be stiffened with longitudinal stiffeners (clause 7.3.5), which is not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-1406", "mechanical/G-2302", "mechanical/G-2304"),
        formula=_formula,
    )
)
