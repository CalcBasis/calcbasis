"""mechanical/R-4112 — Bars of a concrete member in tension with or without a moment (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    least_ratio,
    weak_concrete,
)
from ._column import (
    BAR_GRADE,
    SECTION,
    SEISMIC,
    section_of,
)

CALC_ID = "mechanical/R-4112"


def _formula(v, ctx):
    part = section_of(v, CALC_ID)
    gamma = v["seismic_factor"]
    pull, moment = gamma * v["force"] * 1000.0, gamma * v["moment"] * 1e6
    b, h, h0, near, fy, arm = part.b, part.h, part.h0, part.near, part.fy, part.arm
    apart = moment / pull
    other = apart + h / 2.0 - near
    ratio = least_ratio(v["concrete"], v["steel"])
    inside = apart <= h / 2.0 - part.far
    result = {"eccentricity": apart, "small_eccentricity": 1.0 if inside else 0.0}
    if v["layout"] == "equal":
        far = close = pull * other / (fy * arm)
        least_far = least_near = ratio * b * h
        if near != part.far:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: equal bars need equal covers.", hint="Leave out compression_cover."
            )
    elif inside:
        far, close = pull * other / (fy * arm), pull * (h / 2.0 - apart - part.far) / (fy * arm)
        least_far = least_near = ratio * b * h
    else:
        outer = pull * (apart - h / 2.0 + part.far)
        limit = part.limit
        least_far, least_near = ratio * b * h, 0.0
        close = max((outer - part.stress * b * limit * (h0 - limit / 2.0)) / (fy * arm), 0.0)
        if close > 0.0:
            least_near = 0.0020 * b * h
            close = max(close, least_near)
        rest = max(outer - fy * close * arm, 0.0)
        x = h0 * (1.0 - math.sqrt(max(1.0 - 2.0 * rest / (part.stress * b * h0**2), 0.0)))
        far = (part.stress * b * x + fy * close + pull) / fy
        if close > 0.0 and x < 2.0 * near:
            far = pull * other / (fy * arm)
        result["block_depth"] = x
    result.update(
        {
            "far_steel": max(far, least_far),
            "near_steel": max(close, least_near),
            "far_by_force": far,
            "near_by_force": close,
            "least_side": least_far,
        }
    )
    result["steel_ratio"] = 100.0 * (result["far_steel"] + result["near_steel"]) / (b * h)
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars of a concrete member in tension with or without a moment (GB/T 50010)",
        version="1.0.0",
        summary="Bars at the two faces of a rectangular concrete member under a central or eccentric pull, to GB/T 50010, 6.2.22 and 6.2.23.",
        keywords=(
            "tension member",
            "tie",
            "eccentric tension",
            "hanger",
            "轴心受拉",
            "偏心受拉",
            "大偏心受拉",
            "小偏心受拉",
            "拉杆配筋",
            "受拉构件",
            "GB 50010",
        ),
        inputs=(
            positive("force", "Design pull along the member.", "kN", "N"),
            zero("moment", "Design moment.", "kN*m", "M", "a central pull"),
            *SECTION,
            positive(
                "tension_cover", "Distance from the edge to the centre of the bars that the moment pulls.", "mm", "a_s"
            ),
            positive(
                "compression_cover",
                "The same for the bars at the other face. Left out: the same as tension_cover.",
                "mm",
                "a'_s",
                False,
            ),
            CONCRETE_GRADE,
            BAR_GRADE,
            Param(
                "layout",
                "equal: the same bars at both faces. least: different bars, for a moment that always acts the same way.",
                kind="choice",
                choices=("equal", "least"),
                default="equal",
                default_reason="the usual tie",
            ),
            SEISMIC,
        ),
        outputs=(
            Output("far_steel", "Bars at the face that the moment pulls.", "mm**2", "A_s"),
            Output("near_steel", "Bars at the other face.", "mm**2", "A'_s"),
            Output("far_by_force", "Bars at the pulled face that the load needs.", "mm**2", "A_1"),
            Output("near_by_force", "Bars at the other face that the load needs.", "mm**2", "A_2"),
            Output("least_side", "Least bars of the pulled face.", "mm**2", "A_min"),
            Output("steel_ratio", "All bars over the gross section.", "percent", "ρ"),
            Output("eccentricity", "Moment over pull.", "mm", "e_0"),
            Output(
                "small_eccentricity",
                "1 if the pull acts between the bars, so that the whole section is in tension, else 0.",
                "1",
                "k_s",
            ),
            Output("block_depth", "Depth of the stress block for a pull outside the bars.", "mm", "x"),
        ),
        formulas=(
            "e_0 = M/N, pull between the bars: e_0 ≤ h/2 − a_s",
            "between the bars or layout equal: A_1 = N·(h/2 − a'_s + e_0)/(f_y·(h_0 − a'_s))",
            "between the bars, layout least: A_2 = N·(h/2 − a_s − e_0)/(f_y·(h_0 − a'_s))",
            "outside: N·(e_0 − h/2 + a_s) = α_1·f_c·b·x·(h_0 − x/2) + f'_y·A_2·(h_0 − a'_s), x ≤ ξ_b·h_0, A_2 = 0 where it is not needed",
            "outside: A_1 = (N + α_1·f_c·b·x + f'_y·A_2)/f_y",
            "A_min = max(0.20 %, 0.45·f_t/f_y)·b·h; compressed bars that count: 0.20 % of b·h",
            "with an earthquake γ_RE·N and γ_RE·M in place of N and M",
        ),
        assumptions=("Concrete carries no tension.",),
        limitations=(
            SCOPE,
            "The crack width often needs more bars than the strength. It is checked apart (R-2401).",
            "Bars of ties must not be lapped, they are welded or joined with couplers.",
            "Edge and corner columns with a small eccentric pull in an earthquake get 25 % more bars (11.4.13).",
        ),
        sources=(
            gb50010("6.2.22, 6.2.23", "Central and eccentric tension."),
            gb50010("Table 8.5.1, 8.4.2", "Least steel, and no laps in ties."),
        ),
        related=(
            "mechanical/R-4104",
            "mechanical/R-2401",
            "mechanical/R-4201",
        ),
        formula=_formula,
    )
)
