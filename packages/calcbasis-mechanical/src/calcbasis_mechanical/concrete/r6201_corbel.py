"""mechanical/R-6201 — Corbel on a concrete column (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    weak_concrete,
)

CALC_ID = "mechanical/R-6201"


def _formula(v, ctx):
    b, h, edge, out = v["width"], v["height"], v["edge_height"], v["projection"]
    if edge > h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: edge_height is above height.", hint="The corbel is highest at the column."
        )
    slope = (h - edge) / out
    depth = edge - v["tension_cover"] + out * min(slope, 1.0)
    if depth <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover leaves no effective depth.",
            hint="Check the sizes of the corbel.",
        )
    span = max(v["distance"] + 20.0, 0.0)
    if span > depth * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load stands {span:.4g} mm from the column, further than the effective depth of {depth:.4g} mm.",
            hint="Design it as a cantilever beam, or make the corbel deeper.",
        )
    vertical, pull = v["service_load"] * 1000.0, v["service_pull"] * 1000.0
    rest = 1.0 - 0.5 * pull / vertical
    if rest <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the horizontal force is too large for this rule.",
            hint="service_pull must stay below twice service_load.",
        )
    fc, ft, ftk = CONCRETE[v["concrete"]]
    fy = STEEL[v["steel"]][1]
    unit = (0.65 if v["crane"] == "yes" else 0.80) * rest * ftk * b
    limit = unit * depth / (0.5 + span / depth)
    least_depth = (0.5 * vertical + math.sqrt(0.25 * vertical**2 + 4.0 * unit * vertical * span)) / (2.0 * unit)
    main = v["load"] * 1000.0 * max(span, 0.3 * depth) / (0.85 * fy * depth)
    least = max(0.0020, 0.45 * ft / fy) * b * h
    carried = max(main, least)
    anchor = 1.2 * v["pull"] * 1000.0 / fy
    result = {
        "effective_depth": depth,
        "load_distance": span,
        "span_ratio": span / depth,
        "crack_limit": limit / 1000.0,
        "crack_utilization": 100.0 * vertical / limit,
        "needed_depth": least_depth,
        "main_steel": carried + anchor,
        "load_steel": main,
        "least_steel": least,
        "pull_steel": anchor,
        "tie_steel": carried / 2.0,
        "tie_zone": 2.0 * depth / 3.0,
    }
    if vertical > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            f"The corbel would crack under service loads. It needs an effective depth of {least_depth:.4g} mm.",
        )
    if edge < max(h / 3.0, 200.0) * (1.0 - 1e-9):
        ctx.warn("edge_too_low", f"The outer edge must be at least {max(h / 3.0, 200.0):.4g} mm high.")
    if carried > 0.0060 * b * depth * (1.0 + 1e-9):
        ctx.warn(
            "much_steel",
            "The bars for the vertical force should stay below 0.60 % of the section. Make the corbel deeper.",
        )
    if span >= 0.3 * depth:
        result["bent_steel"] = max(carried / 2.0, 2.0 * math.pi * 12.0**2 / 4.0)
    if v["bearing_area"] is not None:
        stress = vertical / v["bearing_area"]
        result.update({"bearing_stress": stress, "bearing_limit": 0.75 * fc})
        if stress > 0.75 * fc * (1.0 + 1e-9):
            ctx.warn("bearing_too_small", "The plate under the beam presses too hard on the concrete. Make it larger.")
    if v["steel_area"] is not None:
        result["steel_utilization"] = 100.0 * (carried + anchor) / v["steel_area"]
        if carried + anchor > v["steel_area"] * (1.0 + 1e-9):
            ctx.warn("too_little_steel", "The given bars are below the area that is needed.")
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Corbel on a concrete column (GB/T 50010)",
        version="1.0.0",
        summary="Size and bars of a short corbel that carries a crane beam or another beam: crack limit of the section, main bars, ties and bent bars, to GB/T 50010, 9.3.10 to 9.3.13.",
        keywords=(
            "corbel",
            "bracket",
            "crane beam support",
            "short cantilever",
            "牛腿",
            "柱牛腿",
            "吊车梁牛腿",
            "剪跨比",
            "裂缝控制系数",
            "牛腿纵向受拉钢筋",
            "GB 50010",
        ),
        inputs=(
            positive("load", "Design value of the vertical force.", "kN", "F_v"),
            zero(
                "pull",
                "Design value of the horizontal force that pulls away from the column.",
                "kN",
                "F_h",
                "no horizontal force",
            ),
            positive("service_load", "Vertical force under the characteristic combination of loads.", "kN", "F_vk"),
            zero("service_pull", "Horizontal force under the same combination.", "kN", "F_hk", "no horizontal force"),
            Param("crane", "yes: the corbel carries a crane beam.", kind="choice", choices=("no", "yes")),
            Param(
                "distance",
                "Distance from the face of the lower column to the vertical force. Negative if the force stands above the column. 20 mm for erection are added.",
                unit="mm",
                symbol="a_1",
            ),
            positive("width", "Width of the corbel, mostly that of the column.", "mm", "b"),
            positive("height", "Height of the corbel at the face of the column.", "mm", "h"),
            positive("edge_height", "Height of the outer edge.", "mm", "h_1"),
            positive("projection", "Length of the corbel from the face of the column.", "mm", "c"),
            Param(
                "tension_cover",
                "Distance from the top of the corbel to the centre of the main bars.",
                unit="mm",
                symbol="a_s",
                default=40.0,
                default_reason="one layer of bars with the usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONCRETE_GRADE,
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=("HRB400", "HRB500"),
            ),
            positive("bearing_area", "Area of the plate under the beam.", "mm**2", "A_l", False),
            positive("steel_area", "Area of the main bars, if it is known.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("main_steel", "Main bars at the top that are needed.", "mm**2", "A_n"),
            Output("crack_limit", "Largest service load without wide cracks.", "kN", "F_u"),
            Output("crack_utilization", "Service load over this limit.", "percent", "η_c"),
            Output("needed_depth", "Effective depth that is needed for it.", "mm", "h_n"),
            Output("steel_utilization", "Needed over given bars.", "percent", "η_s"),
            Output("load_steel", "Bars for the vertical force by the formula.", "mm**2", "A_v"),
            Output("least_steel", "Least bars for the vertical force.", "mm**2", "A_min"),
            Output("pull_steel", "Bars for the horizontal force.", "mm**2", "A_h"),
            Output("tie_steel", "Least area of all ties in the upper part.", "mm**2", "A_t"),
            Output("tie_zone", "Height of this upper part.", "mm", "h_t"),
            Output("bent_steel", "Least area of the bent bars. Only for a/h_0 from 0.3.", "mm**2", "A_b"),
            Output("effective_depth", "Effective depth at the column.", "mm", "h_0"),
            Output("load_distance", "Distance of the force that counts.", "mm", "a"),
            Output("span_ratio", "Distance over effective depth.", "1", "λ"),
            Output("bearing_stress", "Pressure under the plate.", "MPa", "σ_l"),
            Output("bearing_limit", "Largest pressure.", "MPa", "σ_max"),
        ),
        formulas=(
            "F_u = β·(1 − 0.5·F_hk/F_vk)·f_tk·b·h_0/(0.5 + λ), β = 0.65 under crane beams, else 0.80, η_c = F_vk/F_u",
            "h_0 = h_1 − a_s + c·min(tan α, 1), tan α = (h − h_1)/c",
            "a = max(a_1 + 20 mm, 0), λ = a/h_0 ≤ 1",
            "A_n = max(A_v, A_min) + A_h, A_v = F_v·max(a, 0.3·h_0)/(0.85·f_y·h_0), A_h = 1.2·F_h/f_y",
            "A_min = max(0.20 %, 0.45·f_t/f_y)·b·h",
            "A_t = max(A_v, A_min)/2 within h_t = 2·h_0/3",
            "λ ≥ 0.3: A_b = max(A_v/2, A_min/2, 2 bars of 12 mm)",
            "σ_l = F_vk/A_l ≤ σ_max = 0.75·f_c, η_s = A_n/A_s",
            "h_n: the h_0 at which F_u = F_vk",
        ),
        assumptions=(
            "The corbel acts as a small truss: bars at the top pull, and a sloping strut presses on the column.",
        ),
        limitations=(
            SCOPE,
            "Only for loads closer to the column than h_0. Longer ones are cantilever beams.",
            "The outer edge needs h_1 ≥ max(h/3, 200 mm). Use at least 4 main bars of 12 mm, which go down 150 mm into the lower column.",
            "Ties are 6 to 12 mm thick and 100 to 150 mm apart.",
            "The main bars need their anchorage in the column (R-6005).",
            "The least steel is taken from the full height h, the safe choice. Corbels in earthquakes also need 11.5.3 and 11.5.4.",
        ),
        sources=(
            gb50010("9.3.10", "Size of the corbel."),
            gb50010("9.3.11 to 9.3.13", "Main bars, ties and bent bars."),
        ),
        related=(
            "mechanical/R-6005",
            "mechanical/C-1411",
            "mechanical/R-2107",
        ),
        formula=_formula,
    )
)
