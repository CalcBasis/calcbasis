"""mechanical/R-2005 — Bending strength of a ring-shaped section (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._ring import RING, ring_strength

CALC_ID = "mechanical/R-2005"


def _formula(v, ctx):
    found = ring_strength(v, 0.0, CALC_ID)
    strength = (found.concrete + found.bars) / 1e6
    result = {
        "moment_strength": strength,
        "pressed_share": found.pressed,
        "pulled_share": found.pulled,
        "concrete_part": found.concrete / 1e6,
        "bar_part": found.bars / 1e6,
        "ring_area": found.area,
        "steel_ratio": 100.0 * v["bar_area"] / found.area,
    }
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / strength
        if v["moment"] > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    if not found.ring:
        ctx.warn(
            "counted_as_full_circle",
            "The pressed zone lies inside the wall. As E.0.3 allows, the formulas for a full round section are used.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength of a ring-shaped section (GB/T 50010)",
        version="1.0.0",
        summary="Bending strength of a hollow round concrete member with bars spread evenly around, such as a pole or a pipe, to GB/T 50010, E.0.3.",
        keywords=(
            "ring section",
            "hollow round section",
            "annular section",
            "pole",
            "pipe",
            "bending strength",
            "GB 50010",
            "环形截面",
            "受弯承载力",
            "沿周边均匀配筋",
            "电杆",
            "空心圆截面",
        ),
        inputs=(
            positive("moment", "Design bending moment.", "kN*m", "M", False),
            *RING,
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m", "M_u"),
            Output("utilization", "Moment over the strength.", "percent", "η"),
            Output("pressed_share", "Share of the ring that is pressed.", "1", "α"),
            Output("pulled_share", "Share of the bars that is pulled.", "1", "α_t"),
            Output("concrete_part", "Part of the concrete.", "kN*m", "M_c"),
            Output("bar_part", "Part of the bars.", "kN*m", "M_s"),
            Output("ring_area", "Area of the ring.", "mm**2", "A"),
            Output("steel_ratio", "Area of the bars over the area of the ring.", "percent", "ρ"),
        ),
        formulas=(
            "α·α_1·f_c·A + (α − α_t)·f_y·A_s = 0, α_t = 1 − 1.5·α",
            "M_u = α_1·f_c·A·(r_1 + r_2)·sin(π·α)/(2·π) + f_y·A_s·r_s·(sin(π·α) + sin(π·α_t))/π",
            "α < arccos(2·r_1/(r_1 + r_2))/π: full circle with α·α_1·f_c·A_2·(1 − sin(2·π·α)/(2·π·α)) + (α − α_t)·f_y·A_s = 0, α_t = 1.25 − 2·α",
            "then M_u = (2/3)·α_1·f_c·A_2·r_2·sin³(π·α)/π + f_y·A_s·r_s·(sin(π·α) + sin(π·α_t))/π, A_2 = π·r_2²",
            "η = M/M_u",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The axial force is zero, as E.0.2 says for members in bending.",
        ),
        limitations=(
            SCOPE,
            "For at least 6 bars and an inner radius of at least half of the outer one.",
            "Shear, the thin wall under local loads and the least bars are not checked.",
        ),
        sources=(
            gb50010("E.0.2 and E.0.3", "Ring section in bending."),
            gb50010("E.0.4", "Full round section, for a thin pressed zone."),
        ),
        related=(
            "mechanical/C-6803",
            "mechanical/C-6806",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
