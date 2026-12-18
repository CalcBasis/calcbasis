"""mechanical/G-3401 — shear strength of I-shape webs without tension field action, AISC 360 section G2.1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3401"

AISC_G2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, section G2.1 "
    "(shear strength of webs without tension field action)",
    publisher="AISC",
    license_status="method_cited",
    note="V_n = 0.6·F_y·A_w·C_v1. Webs of rolled I shapes with h/t_w ≤ 2.24·√(E/F_y): C_v1 = 1.0 with φ_v = 1.00 "
    "and Ω_v = 1.50. Other webs: C_v1 from h/t_w and the plate buckling coefficient k_v, with φ_v = 0.90 and "
    "Ω_v = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def shear_coefficient(rolled: bool, ratio: float, e: float, fy: float, kv: float) -> tuple[float, float, float]:
    """C_v1, φ_v and Ω_v."""
    if rolled and ratio <= 2.24 * math.sqrt(e / fy):
        return 1.0, 1.00, 1.50
    limit = 1.10 * math.sqrt(kv * e / fy)
    return (1.0 if ratio <= limit else limit / ratio), 0.90, 1.67


def _formula(v, ctx):
    spacing = v["stiffener_spacing_ratio"]
    kv = 5.34 if spacing is None or spacing > 3.0 else 5.0 + 5.0 / spacing**2
    cv1, phi, omega = shear_coefficient(
        v["section"] == "rolled_i", v["web_slenderness"], v["elastic_modulus"], v["yield_strength"], kv
    )
    web_area = v["depth"] * v["web_thickness"]
    nominal = 0.6 * v["yield_strength"] * web_area * cv1 / 1000.0
    available = phi * nominal if v["design_basis"] == "LRFD" else nominal / omega
    out = {"available_strength": available, "nominal_strength": nominal, "cv1": cv1, "kv": kv, "web_area": web_area}
    if cv1 < 1.0:
        ctx.warn(
            "web_shear_buckling",
            f"C_v1 = {cv1:.3f}: the web buckles in shear before it yields, which lowers the strength.",
        )
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required shear is {out['utilization']:.2f} times the available shear strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of I-shape webs (AISC 360 G2.1)",
        version="1.0.0",
        summary=(
            "Shear strength of the web of an I-shaped member or channel by AISC 360 section G2.1, without "
            "tension field action: V_n = 0.6·F_y·A_w·C_v1 with A_w = d·t_w. For rolled I shapes with "
            "h/t_w ≤ 2.24·√(E/F_y), which covers almost all W shapes in 50 ksi steel, C_v1 = 1.0 with φ_v = 1.00 "
            "(Ω_v = 1.50). For other webs C_v1 falls below 1.0 once h/t_w exceeds 1.10·√(k_v·E/F_y), and "
            "φ_v = 0.90 (Ω_v = 1.67)."
        ),
        keywords=(
            "AISC 360",
            "G2.1",
            "shear strength",
            "web shear",
            "Cv1",
            "beam shear",
            "LRFD",
            "ASD",
            "美标",
            "腹板受剪",
            "受剪承载力",
            "抗剪强度",
            "腹板剪切屈曲",
        ),
        inputs=(
            Param(
                "section",
                "rolled_i: web of a rolled I shape, which may use φ_v = 1.00 when h/t_w ≤ 2.24·√(E/F_y). other: "
                "built-up I shapes, channels and any web outside that rule.",
                kind="choice",
                choices=("rolled_i", "other"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A992. No default: it "
                "depends on the steel.",
                unit="MPa",
                symbol="F_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by the Specification have yield stresses of about 36 to 100 ksi.",
            ),
            Param(
                "depth", "Overall depth of the section.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "web_slenderness",
                "h/t_w: clear web depth (between fillets for rolled shapes) over the web thickness.",
                symbol="h/t_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "LRFD: φ_v·V_n, to compare with factored loads. ASD: V_n/Ω_v, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "stiffener_spacing_ratio",
                "a/h, clear distance between transverse stiffeners over the web depth. Optional: left out, the "
                "web is unstiffened and k_v = 5.34.",
                symbol="a/h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "required_strength",
                "Required shear strength on the same basis (V_u for LRFD, V_a for ASD). Optional.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_v·V_n (LRFD) or V_n/Ω_v (ASD).", "kN", "V_c"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "V_n"),
            Output("cv1", "Web shear strength coefficient.", "1", "C_v1"),
            Output("utilization", "required_strength / available strength (when the shear is given).", "1"),
            Output("kv", "Web plate shear buckling coefficient.", "1", "k_v", intermediate=True),
            Output("web_area", "Web area d·t_w.", "mm**2", "A_w", intermediate=True),
        ),
        formulas=(
            "V_n = 0.6·F_y·A_w·C_v1,   A_w = d·t_w",
            "rolled I shape with h/t_w ≤ 2.24·√(E/F_y): C_v1 = 1.0, φ_v = 1.00, Ω_v = 1.50",
            "otherwise φ_v = 0.90, Ω_v = 1.67 and: h/t_w ≤ 1.10·√(k_v·E/F_y): C_v1 = 1.0",
            "h/t_w > 1.10·√(k_v·E/F_y): C_v1 = 1.10·√(k_v·E/F_y)/(h/t_w)",
            "k_v = 5.34 without transverse stiffeners or with a/h > 3; k_v = 5 + 5/(a/h)² otherwise",
        ),
        assumptions=("Shear in the plane of the web of a doubly or singly symmetric I shape or channel.",),
        limitations=(
            "Tension field action (G2.2), HSS and box sections (G4, G5) and weak-axis shear (G6) are not covered.",
            "Web local effects under concentrated forces (J10) are separate checks.",
        ),
        sources=(AISC_G2,),
        related=("mechanical/G-3001", "mechanical/G-1402", "mechanical/G-3406"),
        formula=_formula,
    )
)
