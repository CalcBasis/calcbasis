"""mechanical/R-4104 — Bars of a rectangular column with axial force and moment (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    weak_concrete,
)
from ._column import (
    AXIAL,
    BAR_GRADE,
    COVERS,
    SECTION,
    SEISMIC,
    column_steel,
    extra_eccentricity,
    least_total,
    section_of,
    solve,
)

CALC_ID = "mechanical/R-4104"


def _formula(v, ctx):
    part = section_of(v, CALC_ID)
    gamma = v["seismic_factor"]
    force, moment = gamma * v["force"] * 1000.0, gamma * v["moment"] * 1e6
    b, h = part.b, part.h
    first, extra = moment / force, extra_eccentricity(h)
    start = first + extra
    side = 0.0020 * b * h
    least = least_total(v["concrete"], v["steel"]) * b * h
    if v["layout"] == "equal":
        if part.near != part.far:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: equal bars need equal covers.", hint="Leave out compression_cover."
            )

        def spare(area: float) -> float:
            found = part.strength(force, area, area)
            return -1.0 if found is None else found[0] - force * start

        most = 0.10 * b * h
        if spare(most) < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: even 20 % of bars would not carry this load.",
                hint="Use a larger section or stronger concrete.",
            )
        area = 0.0 if spare(0.0) >= 0.0 else solve(spare, 0.0, most)
        far = near = max(area, side, least / 2.0)
        found = part.strength(force, max(area, 1e-9), max(area, 1e-9))
        x = found[1]
        small = 1.0 if x is not None and x > part.limit else 0.0
        by_load = 2.0 * area
    else:
        bars = column_steel(part, force, start, first - extra)
        far, near, small = bars["far"], bars["near"], bars["small"]
        x = bars["depth"] if bars["depth"] >= 2.0 * part.near else None
        by_load = far + near
        if by_load < least:
            near += least - by_load
    total = far + near
    result = {
        "far_steel": far,
        "near_steel": near,
        "total_steel": total,
        "steel_ratio": 100.0 * total / (b * h),
        "steel_by_force": by_load,
        "least_steel": least,
        "small_eccentricity": small,
        "start_eccentricity": start,
        "extra_eccentricity": extra,
        "limit_depth": part.limit,
    }
    if x is not None:
        result["block_depth"] = min(x, h)
    if total > 0.05 * b * h * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "More than 5 % of bars. Use a larger section or stronger concrete (9.3.1).")
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars of a rectangular column with axial force and moment (GB/T 50010)",
        version="1.0.0",
        summary="Bars at the two faces of a rectangular concrete column under compression and bending, equal at both faces or as light as possible, to GB/T 50010, 6.2.17.",
        keywords=(
            "eccentric compression",
            "column reinforcement",
            "symmetric reinforcement",
            "large eccentricity",
            "small eccentricity",
            "偏心受压",
            "大偏心",
            "小偏心",
            "对称配筋",
            "非对称配筋",
            "柱配筋计算",
            "GB 50010",
        ),
        inputs=(
            AXIAL,
            not_negative("moment", "Design moment with the second-order effects of R-4101 and R-4102.", "kN*m", "M"),
            *SECTION,
            *COVERS,
            CONCRETE_GRADE,
            BAR_GRADE,
            Param(
                "layout",
                "equal: the same bars at both faces, as in most columns. least: different bars, as few as possible, for a moment that always acts the same way.",
                kind="choice",
                choices=("equal", "least"),
                default="equal",
                default_reason="wind and earthquakes come from both sides",
            ),
            SEISMIC,
        ),
        outputs=(
            Output("far_steel", "Bars at the face far from the force.", "mm**2", "A_s"),
            Output("near_steel", "Bars at the face near the force.", "mm**2", "A'_s"),
            Output("total_steel", "Bars at both faces.", "mm**2", "A_t"),
            Output("steel_ratio", "Both over the gross section, at most 5 %.", "percent", "ρ"),
            Output(
                "steel_by_force",
                "Both as the load needs them. With layout least the minimum of each face is in it.",
                "mm**2",
                "A_N",
            ),
            Output("least_steel", "Least bars of the whole column.", "mm**2", "A_min"),
            Output(
                "small_eccentricity",
                "1 for small eccentricity, where the far bars do not yield in tension, else 0.",
                "1",
                "k_s",
            ),
            Output("start_eccentricity", "Eccentricity with the extra part.", "mm", "e_i"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
            Output("block_depth", "Depth of the stress block. Left out where the near bars do not yield.", "mm", "x"),
            Output("limit_depth", "Depth up to which the far bars yield.", "mm", "x_b"),
        ),
        formulas=(
            "e_i = M/N + e_a, e_a = max(20 mm, h/30), e = e_i + h/2 − a_s",
            "N = α_1·f_c·b·x + f'_y·A'_s − σ_s·A_s",
            "N·e = α_1·f_c·b·x·(h_0 − x/2) + f'_y·A'_s·(h_0 − a'_s)",
            "σ_s = f_y for x ≤ x_b = ξ_b·h_0, else E_s·ε_cu·(β_1·h_0/x − 1), between −f'_y and f_y",
            "x < 2·a'_s: N·(e_i − h/2 + a'_s) = f_y·A_s·(h_0 − a'_s)",
            "layout least, N > f_c·b·h: N·(h/2 − a'_s − M/N + e_a) ≤ f_c·b·h·(h/2 − a'_s) + f'_y·A_s·(h_0 − a'_s)",
            "each face at least 0.20 % of b·h, both together A_min = 0.60, 0.55, 0.50 % of b·h, 0.10 % more above C60",
            "with an earthquake γ_RE·N and γ_RE·M in place of N and M",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The compressed concrete carries an equal stress over the depth x.",
        ),
        limitations=(
            SCOPE,
            "Bars at the other two faces are not counted.",
            "Bending in the other direction, and buckling out of the plane of bending, need their own check (mechanical/R-4001 with the whole bars).",
            "The stress of the far bars follows from the strain, equation 6.2.8-1. Tables made with the shorter linear formula 6.2.8-3 differ a little for small eccentricity.",
            "In an earthquake the least steel is higher (R-4305).",
        ),
        sources=(
            gb50010(
                "6.2.17, 6.2.5, 6.2.8, 6.2.14", "Equilibrium of the section, extra eccentricity and stress of the bars."
            ),
            gb50010("Table 8.5.1, Table 11.1.6", "Least steel and factor for an earthquake."),
        ),
        related=(
            "mechanical/R-4101",
            "mechanical/R-4105",
            "mechanical/R-4109",
            "mechanical/R-4001",
        ),
        formula=_formula,
    )
)
