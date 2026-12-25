"""mechanical/C-5403 — Crack width and shear of a basement wall or slab (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import not_negative, positive, shear_depth_factor
from ._raft_slab import BARS, GRADE

CALC_ID = "mechanical/C-5403"


def _formula(v, ctx):
    h, d, cover = v["height"], v["bar_diameter"], v["cover"]
    h0 = h - cover - d / 2.0
    if h0 <= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars lie in the middle of the section.",
            hint="cover runs from the bar to the face in tension.",
        )
    _, ft, ftk = CONCRETE[v["concrete"]]
    fyk, _, modulus = STEEL[v["steel"]]
    area = math.pi * d**2 / 4.0 * 1000.0 / v["bar_spacing"]
    stress = v["lasting_moment"] * 1e6 / (0.87 * h0 * area)
    ratio = area / (0.5 * 1000.0 * h)
    used = max(ratio, 0.01)
    uneven = min(max(1.1 - 0.65 * ftk / (used * stress), 0.2), 1.0)
    grip = 0.7 if v["steel"] == "HPB300" else 1.0
    cs = min(max(cover, 20.0), 65.0)
    crack = 1.9 * uneven * stress / modulus * (1.9 * cs + 0.08 * d / grip / used)
    limit = v["crack_limit"]
    result = {
        "crack_width": crack,
        "utilization": 100.0 * crack / limit,
        "steel_stress": stress,
        "uneven_strain": uneven,
        "tension_ratio": 100.0 * ratio,
        "steel_area": area,
        "effective_depth": h0,
    }
    if crack > limit * (1.0 + 1e-9):
        ctx.warn("cracks_too_wide", f"The cracks open to {crack:.3g} mm, above {limit:g} mm. Use more or thinner bars.")
    if stress > fyk:
        ctx.warn("steel_yields", f"The bars carry {stress:.4g} MPa and yield, so the crack width has no meaning.")
    if v["shear"] is not None:
        factor = shear_depth_factor(h0)
        capacity = 0.7 * factor * ft * h0
        result.update(shear_capacity=capacity, shear_utilization=100.0 * v["shear"] / capacity)
        if v["shear"] > capacity * (1.0 + 1e-9):
            ctx.warn(
                "shear_too_high", f"The section carries {capacity:.4g} kN/m of shear without stirrups. Make it thicker."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width and shear of a basement wall or slab (GB/T 50010)",
        version="1.0.0",
        summary="Largest crack width of a wall or slab in bending under the lasting loads, and its shear strength without stirrups, to GB/T 50010, 7.1.2 and 6.3.3.",
        keywords=(
            "crack width",
            "crack control",
            "basement wall",
            "slab in bending",
            "serviceability",
            "shear without stirrups",
            "裂缝宽度",
            "裂缝验算",
            "地下室外墙",
            "准永久组合",
            "受弯构件",
            "平面外受剪",
            "GB 50010",
        ),
        inputs=(
            positive(
                "lasting_moment",
                "Moment of the lasting loads (quasi-permanent combination, without load factors).",
                "kN*m/m",
                "M_q",
            ),
            positive("height", "Thickness of the wall or slab.", "mm", "h"),
            positive("cover", "Concrete over the bars in tension, up to the bar itself.", "mm", "c_s"),
            positive("bar_diameter", "Diameter of the bars in tension.", "mm", "d"),
            positive("bar_spacing", "Spacing of these bars.", "mm", "s"),
            GRADE,
            BARS,
            not_negative("shear", "Design shear with the load factors, to check it.", "kN/m", "V", False),
            Param(
                "crack_limit",
                "Largest crack width that is allowed.",
                unit="mm",
                symbol="w_lim",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.2,
                default_reason="limit of GB/T 50010, Table 3.4.5, for every class of surroundings except dry rooms, where it is 0.3 mm",
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width with the lasting effects.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η_w"),
            Output("steel_stress", "Stress of the bars in the crack.", "MPa", "σ_s"),
            Output("uneven_strain", "Factor for concrete that helps between the cracks, 0.2 to 1.", "1", "ψ"),
            Output(
                "tension_ratio",
                "Bars over the pulled half of the section. The formula counts at least 1 %.",
                "percent",
                "ρ_te",
            ),
            Output("steel_area", "Steel per metre.", "mm**2/m", "A_s"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
            Output("shear_capacity", "Shear that the section carries without stirrups.", "kN/m", "V_R"),
            Output("shear_utilization", "Shear over this capacity.", "percent", "η_v"),
        ),
        formulas=(
            "w_max = 1.9·ψ·σ_s/E_s·(1.9·c_s + 0.08·d_eq/ρ_te)",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_s), 0.2 ≤ ψ ≤ 1",
            "σ_s = M_q/(0.87·h_0·A_s), h_0 = h − c_s − d/2",
            "ρ_te = A_s/(0.5·h) ≥ 0.01, d_eq = d, or d/0.7 for plain bars",
            "20 mm ≤ c_s ≤ 65 mm in the formula",
            "η_w = w_max/w_lim",
            "V_R = 0.7·β_h·f_t·h_0, β_h = (800/h_0)^(1/4), 800 ≤ h_0 ≤ 2000 mm",
        ),
        assumptions=(
            "One layer of equal bars per face, and pure bending. A pressure along the wall makes the cracks smaller.",
            "The factor 1.9 holds for bending and for bending with pressure.",
        ),
        limitations=(
            SCOPE,
            "Cracks from shrinkage, heat and uneven settlement are not included. They often decide in long walls.",
            "Tanks and other walls against liquids have stricter limits of their own.",
            "HRB500 and HRB400 count as ribbed bars and HPB300 as plain ones.",
        ),
        sources=(
            gb50010(
                "3.4.5, 6.3.3, 7.1.2, 7.1.4", "Limits, shear without stirrups, crack width and stress of the bars."
            ),
        ),
        related=(
            "mechanical/C-5401",
            "mechanical/C-5402",
            "mechanical/C-1406",
            "mechanical/C-1416",
        ),
        formula=_formula,
    )
)
