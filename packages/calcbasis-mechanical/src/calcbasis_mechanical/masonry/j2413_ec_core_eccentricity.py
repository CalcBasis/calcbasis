"""mechanical/J-2413 — eccentricity of a masonry stability core with sway (EN 1996-1-1 Annex B)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-2413"


def _formula(v, ctx):
    load, total, height, depth = v["core_load"], v["building_load"], v["total_height"], v["core_depth"]
    critical = 0.5 * height * total
    if v["rotation_stiffness"] <= critical * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the foundation is too soft: the core would fall over.",
            f"Use a foundation with a rotational stiffness well above {critical:.4g} kN*m/rad.",
        )
    factor = v["rotation_stiffness"] / (v["rotation_stiffness"] - critical)
    first = v["moment"] / load
    added = total / load * 4.5 * depth * (height / (100.0 * depth)) ** 2
    result = factor * (first + added)
    if result >= 0.5 * depth:
        ctx.warn("outside", "The load acts outside the core, so plain masonry cannot carry it.")
    return {
        "eccentricity": 1000.0 * result,
        "moment_with_sway": load * result,
        "relative": result / depth,
        "first_order": 1000.0 * first,
        "additional": 1000.0 * added,
        "magnification": factor,
        "critical_stiffness": critical,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Eccentricity of a masonry stability core with sway (EN 1996-1-1 Annex B)",
        version="1.0.0",
        summary="Total eccentricity at the foot of a masonry core or wall that holds a building upright, with the sway of the core and the rotation of its foundation.",
        keywords=(
            "stability core",
            "sway",
            "total eccentricity",
            "rotational stiffness of foundation",
            "magnification factor",
            "稳定核心",
            "核心筒",
            "侧移",
            "附加偏心",
            "基础转动刚度",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "moment",
                "Design bending moment at the foot of the core from linear theory.",
                unit="kN*m",
                symbol="M_d",
                hard_min=0.0,
            ),
            Param(
                "core_load",
                "Design vertical load of the core at its foot.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_load",
                "Design vertical load of the part of the building that the core holds upright, with the core.",
                unit="kN",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_height",
                "Height of the core above the foundation.",
                unit="m",
                symbol="h_tot",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_depth",
                "Largest size of the core section in the direction of bending.",
                unit="m",
                symbol="d_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotation_stiffness",
                "Rotational stiffness of the foundation or basement that holds the core.",
                unit="kN*m/rad",
                symbol="k_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("eccentricity", "Total eccentricity at the foot.", "mm", "e_t"),
            Output(
                "moment_with_sway", "Moment with sway: the vertical load times the total eccentricity.", "kN*m", "M_t"
            ),
            Output("relative", "Total eccentricity over the depth of the core.", "1", "e_rel"),
            Output("first_order", "Eccentricity without sway.", "mm", "e_1"),
            Output("additional", "Additional eccentricity from the bending of the core.", "mm", "e_c"),
            Output("magnification", "Factor for the rotation of the foundation.", "1", "ξ"),
            Output(
                "critical_stiffness", "Rotational stiffness at which the core would fall over.", "kN*m/rad", "k_crit"
            ),
        ),
        formulas=(
            "e_t = ξ·(M_d/N_Ed + e_c)",
            "ξ = k_r/(k_r − 0.5·h_tot·Q_d)",
            "e_c = Q_d/N_Ed·4.5·d_c·(h_tot/(100·d_c))²",
        ),
        assumptions=(
            "The load of the building spreads evenly over the height, so half of the height counts for the rotation.",
            "The load N_d of the annex is the same as N_Ed, the load at the foot of the core.",
        ),
        limitations=(
            EC_SCOPE,
            "For cores that fail condition 5.4(2), mechanical/J-1311. The annex is informative; look in your National Annex.",
            "The rotational stiffness of a footing depends on the ground, EN 1997. Use a low value.",
        ),
        sources=(en1996("Annex B", "Equations B.1 to B.3 for the total eccentricity."),),
        related=(
            "mechanical/J-1311",
            "mechanical/J-2401",
            "mechanical/J-2403",
        ),
        formula=_formula,
    )
)
