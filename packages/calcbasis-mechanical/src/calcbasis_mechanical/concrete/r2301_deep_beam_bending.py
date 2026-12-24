"""mechanical/R-2301 — Bending of deep and short beams (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/R-2301"
LEAST = {"HPB300": 0.0025, "HRB400": 0.0020, "HRB500": 0.0020}


def _formula(v, ctx):
    grade, steel, b, h, span = v["concrete"], v["steel"], v["width"], v["height"], v["span"] * 1000.0
    ratio = span / h
    if ratio >= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span of {ratio:.4g} times the height is an ordinary beam.",
            hint="Use mechanical/R-2002 or mechanical/R-2001.",
        )
    if ratio <= 2.0:
        cover = (0.1 if v["place"] == "midspan" else 0.2) * h
    elif v["tension_cover"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: above a span of twice the height the real tension_cover counts.",
            hint="Distance from the edge to the centre of the bars.",
        )
    else:
        cover = v["tension_cover"]
    h0 = h - cover
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    fy = STEEL[steel][1]
    stress = stress_block(grade)[0] * CONCRETE[grade][0] * b
    factor = 0.80 + 0.04 * ratio
    most = limit_depth(grade, steel) * h0
    deep = ratio < (2.0 if v["system"] == "simple" else 2.5)

    def arm(area):
        x = max(fy * area / stress, 0.2 * h0)
        return x, 0.6 * span if span < h else factor * (h0 - 0.5 * x)

    def strength(area):
        area = min(area, stress * most / fy)
        return fy * area * arm(area)[1]

    moment = v["moment"] * 1e6
    top = stress * most / fy
    if moment > strength(top) * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete crushes above {strength(top) / 1e6:.4g} kN·m.",
            hint="Make the beam wider or use stronger concrete.",
        )
    low = 0.0
    for _ in range(100):
        middle = 0.5 * (low + top)
        low, top = (middle, top) if strength(middle) < moment else (low, middle)
    least = (LEAST[steel] if deep else least_ratio(grade, steel)) * b * h
    needed = max(top, least)
    area = v["steel_area"] if v["steel_area"] is not None else needed
    result = {
        "steel_area_needed": needed,
        "steel_by_moment": top,
        "least_steel": least,
        "capacity": strength(area) / 1e6,
        "utilization": 100.0 * moment / strength(area),
        "block_depth": arm(min(area, stress * most / fy))[0],
        "lever_arm": arm(min(area, stress * most / fy))[1],
        "span_ratio": ratio,
        "deep": 1.0 if deep else 0.0,
        "effective_depth": h0,
    }
    if area < needed * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The beam needs {needed:.4g} mm² of bars.")
    if area > stress * most / fy * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The bars do not yield before the concrete crushes. Only a part of them is counted.")
    if b < 140.0 and deep:
        ctx.warn("thin_beam", "A deep beam should be at least 140 mm wide (G.0.7).")
    weak_concrete(grade, steel, ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending of deep and short beams (GB/T 50010)",
        version="1.0.0",
        summary="Bars that a deep or short concrete beam (span below five times its height) needs for a bending moment, and the moment that given bars carry, to GB/T 50010, Appendix G.",
        keywords=(
            "deep beam",
            "short beam",
            "transfer beam",
            "lever arm",
            "span to depth ratio",
            "wall beam",
            "深梁",
            "深受弯构件",
            "短梁",
            "内力臂",
            "跨高比",
            "受弯承载力",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Design bending moment at this section.", "kN*m", "M"),
            positive("span", "Effective span.", "m", "l_0"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            Param(
                "system",
                "Beam with one span or over several supports.",
                kind="choice",
                choices=("simple", "continuous"),
            ),
            Param(
                "place",
                "Section that is checked.",
                kind="choice",
                choices=("midspan", "support"),
                default="midspan",
                default_reason="the section with the largest moment",
            ),
            CONCRETE_GRADE,
            BARS,
            positive(
                "tension_cover",
                "Distance from the tension edge to the centre of the bars. Needed above a span of twice the height.",
                "mm",
                "a_s",
                False,
            ),
            positive("steel_area", "Area of the bars, if it is known.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("steel_area_needed", "Bars that the section needs.", "mm**2", "A_n"),
            Output("capacity", "Moment that the bars carry: the given ones, or else the needed ones.", "kN*m", "M_u"),
            Output("utilization", "Moment over this strength.", "percent", "η"),
            Output("steel_by_moment", "Bars from the moment alone.", "mm**2", "A_M"),
            Output("least_steel", "Least bars of the code.", "mm**2", "A_min"),
            Output("lever_arm", "Lever arm between the bars and the compressed concrete.", "mm", "z"),
            Output("block_depth", "Depth of the stress block, at least 0.2 of the effective depth.", "mm", "x"),
            Output("span_ratio", "Span over height.", "1", "r_l"),
            Output("deep", "1 for a deep beam, 0 for a short beam.", "1", "k_d"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
        ),
        formulas=(
            "M_u = f_y·A_s·z, η = M/M_u",
            "z = α_d·(h_0 − x/2), α_d = 0.80 + 0.04·r_l; for l_0 < h: z = 0.6·l_0",
            "x = f_y·A_s/(α_1·f_c·b), 0.2·h_0 ≤ x ≤ ξ_b·h_0",
            "h_0 = h − a_s; for r_l ≤ 2: a_s = 0.1·h at midspan, 0.2·h at a support",
            "r_l = l_0/h, deep beam: r_l < 2, over several supports r_l < 2.5",
            "A_min = ρ_min·b·h; deep beam: 0.20 %, with HPB300 0.25 %; short beam: max(0.20 %, 45·f_t/f_y %)",
            "A_n = max(A_M, A_min), M_u(A_M) = M",
        ),
        assumptions=("The beam is supported at its bottom and loaded at its top.",),
        limitations=(
            SCOPE,
            "The moments of a deep beam over several supports have to come from a plane stress analysis (G.0.1); beam theory is wrong there.",
            "Loads that hang at the bottom need hanger bars (G.0.11).",
            "Bars of a deep beam are spread over the lower part of the height and need full anchorage behind the support (G.0.8, G.0.9).",
            "The bearing pressure at the supports needs its own check (G.0.6).",
        ),
        sources=(
            gb50010("Appendix G, G.0.2", "Strength in bending, lever arm and effective depth."),
            gb50010("Table G.0.12", "Least steel of deep beams."),
        ),
        related=(
            "mechanical/R-2302",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
