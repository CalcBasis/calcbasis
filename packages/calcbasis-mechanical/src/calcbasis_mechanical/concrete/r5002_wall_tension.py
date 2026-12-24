"""mechanical/R-5002 — Concrete wall with axial tension and moment (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    STEEL,
    jgj3,
)
from ._wall import (
    EDGE_BARS,
    EDGE_COVER,
    GAMMA,
    GEOMETRY,
    QUAKE,
    SCOPE_WALL,
    WEB_STEEL,
    effective_length,
)

CALC_ID = "mechanical/R-5002"


def _formula(v, ctx):
    h0 = effective_length(v, CALC_ID)
    gamma = GAMMA if v["earthquake"] == "yes" else 1.0
    force, moment = gamma * v["force"] * 1000.0, gamma * v["moment"] * 1e6
    arm = h0 - v["end_cover"]
    fy, fyw = STEEL[v["steel"]][1], STEEL[v["web_steel"]][1]
    web = v["web_ratio"] / 100.0 * v["thickness"] * arm * fyw

    def strengths(area: float) -> tuple[float, float]:
        return 2.0 * area * fy + web, area * fy * arm + web * arm / 2.0

    # N/N_0u + M/M_wu with M_wu = N_0u·arm/2 gives N + 2·M/arm ≤ N_0u
    needed = max((force + 2.0 * moment / arm - web) / (2.0 * fy), 0.0)
    area = v["end_steel"] if v["end_steel"] is not None else needed
    pull, bend = strengths(area)
    eccentricity = moment / force
    capacity = 1.0 / (1.0 / pull + eccentricity / bend)
    result = {
        "capacity": capacity / gamma / 1000.0,
        "utilization": 100.0 * force / capacity,
        "needed_steel": needed,
        "end_steel_used": area,
        "pure_tension": pull / gamma / 1000.0,
        "pure_bending": bend / gamma / 1e6,
        "eccentricity": eccentricity,
        "web_area": web / fyw,
    }
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("too_weak", "The wall does not carry this load.")
    if eccentricity < arm / 2.0:
        ctx.warn(
            "whole_section_in_tension",
            "The pull lies between the bars of the two ends, so the crack goes through the whole wall. In a coupled wall 7.2.4 asks to avoid this.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete wall with axial tension and moment (JGJ 3)",
        version="1.0.0",
        summary="Strength of a rectangular concrete shear wall under a pull and a moment in its plane, and the bars that its ends need, to JGJ 3, 7.2.9.",
        keywords=(
            "shear wall in tension",
            "wall uplift",
            "coupled wall",
            "eccentric tension",
            "剪力墙偏心受拉",
            "墙肢受拉",
            "抗拔",
            "偏心受拉",
            "JGJ 3",
        ),
        inputs=(
            positive("force", "Design axial tension.", "kN", "N"),
            not_negative("moment", "Design moment in the plane of the wall.", "kN*m", "M"),
            *GEOMETRY,
            EDGE_COVER,
            EDGE_BARS,
            WEB_STEEL,
            positive(
                "web_ratio", "Ratio of the vertical bars spread over the wall, all layers together.", "percent", "ρ_w"
            ),
            positive(
                "end_steel",
                "Bars at one end of the wall, the same at the other end. Left out: the needed bars are used.",
                "mm**2",
                "A_s",
                False,
            ),
            QUAKE,
        ),
        outputs=(
            Output("capacity", "Tension that the wall carries at this eccentricity.", "kN", "N_u"),
            Output("utilization", "Tension over strength.", "percent", "η"),
            Output("needed_steel", "Bars that each end needs for the load.", "mm**2", "A_n"),
            Output("end_steel_used", "Bars at each end that the strength is for.", "mm**2", "A_e"),
            Output("pure_tension", "Strength without a moment.", "kN", "N_0u"),
            Output(
                "pure_bending", "Moment strength without an axial force, by the formula of the code.", "kN*m", "M_wu"
            ),
            Output("eccentricity", "Moment over axial force.", "mm", "e_0"),
            Output("web_area", "Spread bars between the bars of the two ends.", "mm**2", "A_sw"),
        ),
        formulas=(
            "N_u = 1/(1/N_0u + e_0/M_wu), e_0 = M/N, η = N/N_u",
            "N_0u = 2·A_s·f_y + A_sw·f_yw",
            "M_wu = A_s·f_y·(h_w0 − a'_s) + A_sw·f_yw·(h_w0 − a'_s)/2, h_w0 = h_w − a'_s",
            "A_sw = ρ_w·b_w·(h_w0 − a'_s)",
            "A_n = (N + 2·M/(h_w0 − a'_s) − A_sw·f_yw)/(2·f_y)",
            "with an earthquake N_u, N_0u and M_wu are divided by γ_RE = 0.85",
        ),
        assumptions=(
            "Both ends have the same bars.",
            "All bars yield, and the concrete is cracked.",
        ),
        limitations=(
            SCOPE_WALL,
            "Only walls with a rectangular section.",
        ),
        sources=(jgj3("7.2.9, 7.2.4", "Strength of a wall section under tension with bending."),),
        related=(
            "mechanical/R-5001",
            "mechanical/R-5003",
            "mechanical/R-4112",
        ),
        formula=_formula,
    )
)
