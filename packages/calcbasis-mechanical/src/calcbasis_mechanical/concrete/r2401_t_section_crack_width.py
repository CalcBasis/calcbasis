"""mechanical/R-2401 — Crack width of a T- or I-beam with mixed bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BOTTOM_FLANGE,
    CONCRETE_GRADE,
    SCOPE,
    flanges,
    gb50010,
    strain_factor,
)

CALC_ID = "mechanical/R-2401"
ROUGH = {"ribbed": 1.0, "plain": 0.7, "epoxy": 0.8}


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    b, h, h0, grade = v["width"], v["height"], v["effective_depth"], v["concrete"]
    _, _, low_wide, low_thick = flanges({**v, "flange_width": None, "flange_height": None}, CALC_ID)
    bond = ROUGH[v["bar_surface"]]
    rows = v["bars"]
    area = sum(r["count"] * math.pi * r["diameter"] ** 2 / 4.0 for r in rows)
    size = sum(r["count"] * r["diameter"] ** 2 for r in rows) / sum(r["count"] * bond * r["diameter"] for r in rows)
    zone = 0.5 * b * h + (low_wide - b) * low_thick
    real = area / zone
    ratio = max(real, 0.01)
    stress = v["moment"] * 1e6 / (0.87 * h0 * area)
    uneven = strain_factor(grade, ratio, stress, v["repeated_load"] == "yes")
    cover = min(max(v["cover"], 20.0), 65.0)
    if cover != v["cover"]:
        ctx.warn("cover_limited", "The formula uses a cover between 20 and 65 mm, so it does not follow your cover.")
    modulus = 2.1e5 if v["bar_surface"] == "plain" else 2.0e5
    crack = 1.9 * uneven * stress / modulus * (1.9 * cover + 0.08 * size / ratio)
    factor = (0.85 if v["crane_beam"] == "yes" else 1.0) * (0.7 if v["surface_mesh"] == "yes" else 1.0)
    width = crack * factor
    if width > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {width:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    if stress > 400.0:
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above 400 MPa under a service load. Check the strength of the section first.",
        )
    return {
        "crack_width": width,
        "utilization": 100.0 * width / v["allowed_width"],
        "steel_stress": stress,
        "steel_area": area,
        "equivalent_diameter": size,
        "tension_area": zone,
        "steel_ratio": 100.0 * ratio,
        "strain_factor": uneven,
        "reduction": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a T- or I-beam with mixed bars (GB/T 50010)",
        version="1.0.1",
        summary="Largest crack width of a rectangular, T-, inverted T- or I-shaped beam in bending with bars of several diameters under the quasi-permanent load, to GB/T 50010, 7.1.2 and 7.1.4.",
        keywords=(
            "crack width",
            "T-beam",
            "inverted T-beam",
            "mixed bar diameters",
            "equivalent diameter",
            "serviceability",
            "裂缝宽度",
            "最大裂缝宽度",
            "倒T形梁",
            "I形截面",
            "等效直径",
            "有效受拉混凝土面积",
            "裂缝控制",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Moment under the quasi-permanent load.", "kN*m", "M_q"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            Param(
                "bars",
                "Tension bars, one row for each diameter.",
                kind="table",
                min_rows=1,
                max_rows=8,
                fields=(
                    positive("diameter", "Diameter of these bars.", "mm", "d_i"),
                    positive("count", "Number of these bars.", "1", "n_i"),
                ),
            ),
            positive("cover", "Concrete between the outermost tension bars and the surface.", "mm", "c_s"),
            CONCRETE_GRADE,
            *BOTTOM_FLANGE,
            Param(
                "bar_surface",
                "Surface of the bars. epoxy means ribbed bars with an epoxy coating.",
                kind="choice",
                choices=("ribbed", "plain", "epoxy"),
                default="ribbed",
                default_reason="the usual bars in beams",
            ),
            Param(
                "repeated_load",
                "Whether the load repeats directly on the beam. The steel strain then counts as even.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="steady loads",
            ),
            Param(
                "crane_beam",
                "Whether the beam carries a crane but needs no fatigue check (note 1, factor 0.85).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no crane",
            ),
            Param(
                "surface_mesh",
                "Whether a mesh lies in the cover to 9.2.15 (note 2, factor 0.7).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no mesh",
            ),
            Param(
                "allowed_width",
                "Largest crack width that is allowed (Table 3.4.5).",
                unit="mm",
                symbol="w_lim",
                default=0.3,
                default_reason="reinforced concrete in environment class 1; classes 2 and 3 need 0.2 mm",
                hard_min=0.05,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width with long-term effects.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress", "Stress in the bars.", "MPa", "σ_sq"),
            Output("steel_area", "Area of the tension bars.", "mm**2", "A_s"),
            Output("equivalent_diameter", "Diameter that stands for all bars.", "mm", "d_eq"),
            Output("tension_area", "Concrete area in tension that counts.", "mm**2", "A_te"),
            Output("steel_ratio", "Steel over this area, at least 1 %.", "percent", "ρ_te"),
            Output("strain_factor", "Factor for the uneven steel strain between cracks.", "1", "ψ"),
            Output("reduction", "Factor of notes 1 and 2.", "1", "k_r"),
        ),
        formulas=(
            "w_max = k_r·1.9·ψ·σ_sq/E_s·(1.9·c_s + 0.08·d_eq/ρ_te)",
            "σ_sq = M_q/(0.87·h_0·A_s), A_s = Σ n_i·π·d_i²/4",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_sq), 0.2 ≤ ψ ≤ 1, ψ = 1 for repeated load",
            "ρ_te = A_s/A_te ≥ 0.01, A_te = 0.5·b·h + (b_f − b)·h_f",
            "d_eq = Σ n_i·d_i²/(ν·Σ n_i·d_i), ν = 1.0 ribbed, 0.7 plain, 0.8 epoxy",
            "E_s = 200 000 MPa, 210 000 MPa for plain bars (HPB300)",
            "k_r = 0.85 for a crane beam, 0.7 with a mesh, the product for both, else 1; η = w_max/w_lim",
        ),
        assumptions=(
            "The flange on the compressed side has no influence.",
            "The cover counts as 20 to 65 mm.",
        ),
        limitations=(
            SCOPE,
            "Bending alone. For axial forces and rectangles with one bar size use C-1414.",
            "Cracks from shrinkage, temperature and settlement are not covered.",
            "Table 3.4.5 allows 0.4 mm in very dry regions.",
        ),
        sources=(gb50010("7.1.2, 7.1.4, Tables 3.4.5, 7.1.2-1 and 7.1.2-2", "Crack width, steel stress and limits."),),
        related=(
            "mechanical/C-1414",
            "mechanical/R-2402",
            "mechanical/R-2007",
        ),
        formula=_formula,
    )
)
