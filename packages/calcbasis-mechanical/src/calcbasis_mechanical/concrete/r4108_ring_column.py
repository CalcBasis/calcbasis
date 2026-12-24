"""mechanical/R-4108 — Ring-shaped column under axial force and bending (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._column import extra_eccentricity
from ._ring import RING, ring_strength

CALC_ID = "mechanical/R-4108"


def _formula(v, ctx):
    force = v["force"] * 1000.0
    found = ring_strength(v, force, CALC_ID)
    extra = extra_eccentricity(2.0 * v["outer_radius"])
    most = found.concrete + found.bars
    strength = max(most - force * extra, 0.0) / 1e6
    result = {
        "moment_strength": strength,
        "start_eccentricity": most / force,
        "extra_eccentricity": extra,
        "pressed_share": found.pressed,
        "pulled_share": found.pulled,
        "axial_ratio": force / (CONCRETE[v["concrete"]][0] * found.area),
        "ring_area": found.area,
        "steel_ratio": 100.0 * v["bar_area"] / found.area,
    }
    if v["moment"] is not None:
        if strength <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with this force the section carries no moment beyond the extra eccentricity.",
                hint="Use a larger section or more bars.",
            )
        result["utilization"] = 100.0 * v["moment"] / strength
        if v["moment"] > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the strength together with this force.")
    if not found.ring:
        ctx.warn(
            "counted_as_full_circle",
            "The pressed zone lies inside the wall. As E.0.3 allows, the formulas for a full round section are used.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ring-shaped column under axial force and bending (GB/T 50010)",
        version="1.0.0",
        summary="Strength of a hollow round concrete column with bars spread evenly around, under axial force and bending, to GB/T 50010, E.0.3.",
        keywords=(
            "ring section",
            "hollow round column",
            "annular section",
            "eccentric compression",
            "chimney",
            "tower",
            "GB 50010",
            "环形截面",
            "偏心受压",
            "空心圆柱",
            "筒体",
            "压弯承载力",
        ),
        inputs=(
            positive("force", "Design axial compression.", "kN", "N"),
            positive("moment", "Design moment with its second-order effects.", "kN*m", "M", False),
            *RING,
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("moment_strength", "Largest moment together with the force.", "kN*m", "M_u"),
            Output("utilization", "Moment over the strength.", "percent", "η"),
            Output("pressed_share", "Share of the ring that is pressed.", "1", "α"),
            Output("pulled_share", "Share of the bars that is pulled.", "1", "α_t"),
            Output("start_eccentricity", "Eccentricity at failure with the extra part.", "mm", "e_i"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
            Output("axial_ratio", "Axial force over f_c·A.", "1", "n"),
            Output("ring_area", "Area of the ring.", "mm**2", "A"),
            Output("steel_ratio", "Area of the bars over the area of the ring.", "percent", "ρ"),
        ),
        formulas=(
            "N = α·α_1·f_c·A + (α − α_t)·f_y·A_s, α_t = 1 − 1.5·α ≥ 0",
            "N·e_i = α_1·f_c·A·(r_1 + r_2)·sin(π·α)/(2·π) + f_y·A_s·r_s·(sin(π·α) + sin(π·α_t))/π",
            "α < arccos(2·r_1/(r_1 + r_2))/π: N = α·α_1·f_c·A_2·(1 − sin(2·π·α)/(2·π·α)) + (α − α_t)·f_y·A_s, α_t = 1.25 − 2·α",
            "then N·e_i = (2/3)·α_1·f_c·A_2·r_2·sin³(π·α)/π + f_y·A_s·r_s·(sin(π·α) + sin(π·α_t))/π, A_2 = π·r_2²",
            "M_u = N·(e_i − e_a), e_a = max(20 mm, 2·r_2/30)",
            "η = M/M_u, n = N/(f_c·A)",
        ),
        assumptions=("Plane sections stay plane, and concrete carries no tension.",),
        limitations=(
            SCOPE,
            "For at least 6 bars and an inner radius of at least half of the outer one.",
            "The moment must already hold the second-order effects of R-4101 and R-4102.",
            "Buckling of a thin wall and shear are not checked.",
        ),
        sources=(
            gb50010("E.0.3", "Ring section under axial force and bending."),
            gb50010("E.0.4", "Full round section, for a thin pressed zone."),
            gb50010("6.2.5", "Extra eccentricity."),
        ),
        related=(
            "mechanical/R-2005",
            "mechanical/C-6803",
            "mechanical/R-4101",
        ),
        formula=_formula,
    )
)
