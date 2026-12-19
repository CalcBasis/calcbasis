"""mechanical/G-5008 — EN 1993-1-5 effective width of wide flanges for shear lag."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5008"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="3.1, 3.2.1 with Table 3.1, 3.2.2 with Figure 3.3, 3.3 NOTE 3 (2006 edition with corrigendum AC:2009)",
    note="Effective width b_eff = β·b_0 with β from Table 3.1 as a function of κ = α_0·b_0/L_e; edge stress "
    "ratio of Figure 3.3; ultimate limit state factor β^κ of expression (3.5). Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-19.",
)

LOCATIONS = ("sagging", "hogging", "end_support", "cantilever")


def shear_lag_factor(kappa: float, location: str) -> float:
    """β of Table 3.1 for the given κ and verification location."""
    if kappa <= 0.02:
        return 1.0
    if kappa <= 0.70:
        beta_1 = 1.0 / (1.0 + 6.4 * kappa**2)
        beta_2 = 1.0 / (1.0 + 6.0 * (kappa - 1.0 / (2500.0 * kappa)) + 1.6 * kappa**2)
    else:
        beta_1 = 1.0 / (5.9 * kappa)
        beta_2 = 1.0 / (8.6 * kappa)
    if location == "sagging":
        return beta_1
    if location == "end_support":
        return min((0.55 + 0.025 / kappa) * beta_1, beta_1)
    return beta_2


def _formula(v, ctx):
    b0, le, location = v["flange_width"], v["effective_length"], v["location"]
    area, t = v["stiffener_area"], v["plate_thickness"]
    if area is not None and area > 0.0:
        if t is None:
            raise CalcError(
                "invalid_value",
                "The plate thickness is needed to allow for the longitudinal stiffeners.",
                hint="Enter plate_thickness together with stiffener_area, or leave both out for a flange "
                "without longitudinal stiffeners.",
            )
        alpha_0 = math.sqrt(1.0 + area / (b0 * t))
    else:
        alpha_0 = 1.0
    kappa = alpha_0 * b0 / le
    beta = shear_lag_factor(kappa, location)
    beta_ult = max(beta**kappa, beta)
    if b0 < le / 50.0:
        ctx.warn(
            "shear_lag_negligible",
            f"b_0 = {b0:.0f} mm is below L_e/50 = {le / 50.0:.0f} mm: clause 3.1(1) allows shear lag to be "
            "neglected for this flange.",
        )
    return {
        "effective_width_factor": beta,
        "effective_width": beta * b0,
        "ultimate_factor": beta_ult,
        "ultimate_effective_width": beta_ult * b0,
        "edge_stress_ratio": 1.25 * (beta - 0.20) if beta > 0.20 else 0.0,
        "kappa": kappa,
        "alpha_0": alpha_0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 effective width of a wide flange for shear lag",
        version="1.0.0",
        summary=(
            "Effective width of a wide flange allowing for shear lag, EN 1993-1-5 section 3: b_eff = β·b_0 "
            "with β from Table 3.1 for sagging and hogging regions, end supports and cantilevers, as a "
            "function of κ = α_0·b_0/L_e. Longitudinal stiffeners enter through α_0. Also returns the "
            "factor β^κ for the ultimate limit state with limited plastic strains and the ratio of the "
            "stress at the flange edge to the stress at the web."
        ),
        keywords=(
            "shear lag effective width",
            "effective width wide flange",
            "EN 1993-1-5 table 3.1",
            "shear lag factor beta",
            "box girder flange shear lag",
            "effective s width",
            "剪力滞有效宽度",
            "剪力滞系数",
            "宽翼缘有效宽度",
            "欧标剪力滞",
        ),
        inputs=(
            Param(
                "flange_width",
                "Width b_0: the flange outstand, or half the width of an internal flange between webs.",
                unit="mm",
                symbol="b_0",
                **_POS,
            ),
            Param(
                "effective_length",
                "Effective length L_e: the distance between points of zero bending moment. For continuous "
                "beams with similar spans Figure 3.1 gives 0.85·L_1 for an end span, 0.70·L_2 for an inner "
                "span, 0.25·(L_1 + L_2) over an inner support and 2·L_3 for a cantilever.",
                unit="mm",
                symbol="L_e",
                **_POS,
            ),
            Param(
                "location",
                "Where the width is needed: sagging (span region, β_1), hogging (over an inner support, β_2), "
                "end_support (β_0) or cantilever (β_2 at the support and at the end).",
                kind="choice",
                choices=LOCATIONS,
            ),
            Param(
                "stiffener_area",
                "Total area of the longitudinal stiffeners within the width b_0. Leave out for an unstiffened flange.",
                unit="mm**2",
                symbol="A_sl",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "plate_thickness",
                "Thickness of the flange plate; needed with stiffener_area.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width_factor", "Factor β for elastic shear lag.", "1", "β"),
            Output("effective_width", "Effective width for serviceability and fatigue checks.", "mm", "b_eff"),
            Output(
                "ultimate_factor",
                "Factor for the ultimate limit state with limited plastic strains, β^κ but not below β.",
                "1",
                "β^κ",
            ),
            Output(
                "ultimate_effective_width",
                "Width b_0 multiplied by the ultimate limit state factor.",
                "mm",
                "b_eff,ult",
            ),
            Output(
                "edge_stress_ratio",
                "Stress at the far edge of the width b_0 divided by the stress at the web, Figure 3.3.",
                "1",
                "σ_2/σ_1",
            ),
            Output("kappa", "Parameter κ = α_0·b_0/L_e.", "1", "κ", intermediate=True),
            Output("alpha_0", "Factor for longitudinal stiffeners.", "1", "α_0", intermediate=True),
        ),
        formulas=(
            "b_eff = β·b_0",
            "κ = α_0·b_0/L_e with α_0 = √(1 + A_sl/(b_0·t))",
            "κ ≤ 0.02: β = 1.0",
            "0.02 < κ ≤ 0.70: β_1 = 1/(1 + 6.4·κ²), β_2 = 1/(1 + 6.0·(κ − 1/(2500·κ)) + 1.6·κ²)",
            "κ > 0.70: β_1 = 1/(5.9·κ), β_2 = 1/(8.6·κ)",
            "end support: β_0 = (0.55 + 0.025/κ)·β_1 ≤ β_1",
            "ultimate limit state: A_eff = A_c,eff·β^κ ≥ A_c,eff·β",
            "σ_2/σ_1 = 1.25·(β − 0.20) for β > 0.20, otherwise 0",
        ),
        assumptions=(
            "β_1 applies to sagging regions, β_2 to hogging regions and cantilevers, β_0 to end supports, as "
            "in Table 3.1.",
            "The ultimate limit state factor follows NOTE 3 of clause 3.3 (elastic-plastic shear lag), which "
            "is the method the standard recommends unless the National Annex or the application part says "
            "otherwise. For a compression flange it multiplies the area that is effective for plate buckling.",
        ),
        limitations=(
            "The effective lengths of Figure 3.1 hold when adjacent spans differ by no more than 50 % and a "
            "cantilever is no longer than half the adjacent span; otherwise take L_e as the distance between "
            "points of zero moment.",
            "The combined method of clause 3.3 NOTE 2, with α_0 based on the area effective for plate "
            "buckling, is not included.",
            "Stresses under patch loads in the plane of the web (clause 3.2.3) are not covered.",
            "The variation of the effective width along the span (Figure 3.1) is not worked out; the result "
            "is the value at the location chosen.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5004", "mechanical/G-5005"),
        formula=_formula,
    )
)
