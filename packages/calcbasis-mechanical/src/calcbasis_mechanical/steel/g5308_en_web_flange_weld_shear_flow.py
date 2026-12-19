"""mechanical/G-5308 — EN 1993-1-5 design shear flow for web-to-flange welds of plate girders."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5308"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="9.3.5(1) (2006 edition with corrigendum AC:2009)",
    note="Web-to-flange welds may be designed for the nominal shear flow V_Ed/h_w while V_Ed does not exceed "
    "χ_w·f_yw·h_w·t/(√3·γ_M1); for larger shear they are designed for η·f_yw·t/(√3·γ_M1). Method cited; text "
    "not reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on "
    "2026-12-19.",
)


def _formula(v, ctx):
    hw, t, fyw = v["web_depth"], v["web_thickness"], v["web_yield_strength"]
    shear, chi, eta, gamma = v["design_shear"], v["web_factor"], v["eta"], v["gamma_m1"]
    limit = chi * fyw * hw * t / (math.sqrt(3.0) * gamma) * 1e-3
    nominal = shear * 1e3 / hw
    full = eta * fyw * t / (math.sqrt(3.0) * gamma)
    if shear <= limit:
        flow = nominal
    else:
        flow = full
        ctx.warn(
            "full_web_shear_flow",
            f"V_Ed = {shear:.0f} kN exceeds χ_w·f_yw·h_w·t/(√3·γ_M1) = {limit:.0f} kN, so the welds are designed "
            f"for the full shear flow of the web, {full:.0f} N/mm.",
        )
    return {
        "shear_flow": flow,
        "shear_flow_per_weld": flow / v["weld_count"],
        "limit_shear": limit,
        "nominal_shear_flow": nominal,
        "full_shear_flow": full,
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 shear flow for web-to-flange welds",
        version="1.0.0",
        summary=(
            "Design shear flow for the welds between web and flange of a plate girder, EN 1993-1-5 clause "
            "9.3.5: the nominal flow V_Ed/h_w while the shear does not exceed χ_w·f_yw·h_w·t/(√3·γ_M1), and "
            "the full web flow η·f_yw·t/(√3·γ_M1) above that. Returns the flow per unit length in total and "
            "per weld."
        ),
        keywords=(
            "web to flange weld shear flow",
            "plate girder weld design force",
            "EN 1993-1-5 clause 9.3.5",
            "longitudinal shear web flange weld",
            "fillet weld plate girder",
            "腹板翼缘连接焊缝",
            "翼缘焊缝剪力流",
            "板梁焊缝受力",
            "欧标焊缝剪力流",
        ),
        inputs=(
            Param("design_shear", "Design shear force.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param("web_depth", "Clear depth of the web between flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param(
                "web_factor",
                "Factor χ_w for the contribution of the web to the shear buckling resistance, from G-5101.",
                symbol="χ_w",
                hard_max=1.2,
                **_POS,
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
                "weld_count",
                "Number of welds that share the flow at one flange.",
                symbol="n_w",
                default=2,
                default_reason="a fillet weld on each side of the web",
                whole=True,
                hard_min=1,
                hard_max=2,
            ),
        ),
        outputs=(
            Output("shear_flow", "Design shear flow between web and one flange.", "N/mm", "v_Ed"),
            Output("shear_flow_per_weld", "Design shear flow divided by the number of welds.", "N/mm", "v_Ed/n_w"),
            Output("limit_shear", "Shear up to which the nominal flow may be used.", "kN", "V_lim"),
            Output("nominal_shear_flow", "Nominal shear flow V_Ed/h_w.", "N/mm", "V_Ed/h_w", intermediate=True),
            Output("full_shear_flow", "Full shear flow of the web.", "N/mm", "v_full", intermediate=True),
        ),
        formulas=(
            "V_lim = χ_w·f_yw·h_w·t/(√3·γ_M1)",
            "V_Ed ≤ V_lim: v_Ed = V_Ed/h_w",
            "V_Ed > V_lim: v_Ed = η·f_yw·t/(√3·γ_M1)",
        ),
        assumptions=("The flow is the longitudinal shear per unit length of girder between the web and one flange.",),
        limitations=(
            "Only the design force is given here; check the weld itself with the weld calculations for EN 1993-1-8.",
            "Forces across the weld, for example from a load on the flange without a stiffener, and welds "
            "of stiffeners are not included (clause 9.3.5(2)).",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-3409"),
        formula=_formula,
    )
)
