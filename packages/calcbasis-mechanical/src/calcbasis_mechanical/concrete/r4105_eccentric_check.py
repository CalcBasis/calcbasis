"""mechanical/R-4105 — Strength of a rectangular column with axial force and moment (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ..foundations._gb import not_negative, positive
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
    extra_eccentricity,
    least_total,
    section_of,
    solve,
)

CALC_ID = "mechanical/R-4105"


def _formula(v, ctx):
    part = section_of(v, CALC_ID)
    gamma = v["seismic_factor"]
    force, moment = gamma * v["force"] * 1000.0, gamma * v["moment"] * 1e6
    b, h, far = part.b, part.h, v["far_steel"]
    near = v["near_steel"] if v["near_steel"] is not None else far
    first, extra = moment / force, extra_eccentricity(h)
    start = first + extra
    squash = part.force(part.last, far, near)
    end = part.strength(squash, far, near)
    if end is not None and end[0] >= squash * start:
        strength = squash
    else:
        strength = solve(lambda load: load * start - part.strength(load, far, near)[0], 0.0, squash * (1.0 - 1e-13))
    x = part.strength(strength * (1.0 - 1e-12), far, near)[1]
    plain = part.fc * b * h
    turned = h / 2.0 - part.near - (first - extra)
    if near != far and strength > plain and turned > 0.0:
        back = (plain * (h / 2.0 - part.near) + part.fy * far * part.arm) / turned
        if back < strength:
            strength = max(back, plain)
            ctx.warn("far_side_governs", "The side with the lighter bars crushes first (equation 6.2.17-5).")
    result = {
        "capacity": strength / gamma / 1000.0,
        "utilization": 100.0 * force / strength,
        "start_eccentricity": start,
        "extra_eccentricity": extra,
        "small_eccentricity": 1.0 if x is not None and x > part.limit else 0.0,
        "squash_load": squash / gamma / 1000.0,
        "steel_ratio": 100.0 * (far + near) / (b * h),
    }
    if x is not None:
        result["block_depth"] = min(x, h)
        result["far_stress"] = part.far_stress(x)
    found = part.strength(force, far, near)
    if found is not None:
        result["moment_capacity"] = max(found[0] - force * extra, 0.0) / gamma / 1e6
    if force > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The section does not carry this load.")
    if min(far, near) < 0.0020 * b * h * (1.0 - 1e-9) or far + near < least_total(v["concrete"], v["steel"]) * b * h * (
        1.0 - 1e-9
    ):
        ctx.warn("too_little_steel", "The bars are below the least steel of Table 8.5.1.")
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of a rectangular column with axial force and moment (GB/T 50010)",
        version="1.0.0",
        summary="Axial strength of a rectangular concrete column with known bars at the eccentricity of its load, and the moment that it carries together with the given force, to GB/T 50010, 6.2.17.",
        keywords=(
            "eccentric compression",
            "column capacity check",
            "interaction",
            "eccentricity",
            "偏心受压承载力",
            "柱承载力复核",
            "偏心距",
            "截面复核",
            "压弯构件",
            "GB 50010",
        ),
        inputs=(
            AXIAL,
            not_negative("moment", "Design moment with the second-order effects of R-4101 and R-4102.", "kN*m", "M"),
            *SECTION,
            *COVERS,
            CONCRETE_GRADE,
            BAR_GRADE,
            positive("far_steel", "Bars at the face far from the force.", "mm**2", "A_s"),
            positive(
                "near_steel",
                "Bars at the face near the force. Left out: the same as far_steel.",
                "mm**2",
                "A'_s",
                False,
            ),
            SEISMIC,
        ),
        outputs=(
            Output("capacity", "Axial strength at this eccentricity.", "kN", "N_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output(
                "moment_capacity",
                "Moment that the section carries with the given force, after the extra eccentricity. Left out if the force alone is too large.",
                "kN*m",
                "M_u",
            ),
            Output("small_eccentricity", "1 for small eccentricity at the strength, else 0.", "1", "k_s"),
            Output(
                "block_depth",
                "Depth of the stress block at the strength. Left out where the near bars do not yield.",
                "mm",
                "x",
            ),
            Output("far_stress", "Stress of the far bars at the strength, tension positive.", "MPa", "σ_s"),
            Output("start_eccentricity", "Eccentricity with the extra part.", "mm", "e_i"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
            Output("squash_load", "Strength without any moment.", "kN", "N_0"),
            Output("steel_ratio", "All bars over the gross section.", "percent", "ρ"),
        ),
        formulas=(
            "N_u: the point of the strength curve with M_s = N_u·e_i, η = N/N_u",
            "e_i = M/N + e_a, e_a = max(20 mm, h/30)",
            "N = α_1·f_c·b·x + f'_y·A'_s − σ_s·A_s",
            "M_s = α_1·f_c·b·x·(h − x)/2 + f'_y·A'_s·(h/2 − a'_s) + σ_s·A_s·(h/2 − a_s)",
            "σ_s = f_y for x ≤ ξ_b·h_0, else E_s·ε_cu·(β_1·h_0/x − 1), between −f'_y and f_y",
            "x < 2·a'_s: M_s = f_y·A_s·(h_0 − a'_s) + N·(h/2 − a'_s)",
            "different bars, N > f_c·b·h: N_u ≤ (f_c·b·h·(h/2 − a'_s) + f'_y·A_s·(h_0 − a'_s))/(h/2 − a'_s − M/N + e_a)",
            "M_u = M_s − N·e_a at the given N",
            "with an earthquake all strengths are divided by γ_RE",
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
        ),
        sources=(
            gb50010(
                "6.2.17, 6.2.5, 6.2.8, 6.2.14", "Equilibrium of the section, extra eccentricity and stress of the bars."
            ),
            gb50010("Table 8.5.1, Table 11.1.6", "Least steel and factor for an earthquake."),
        ),
        related=(
            "mechanical/R-4104",
            "mechanical/R-4109",
            "mechanical/R-4101",
        ),
        formula=_formula,
    )
)
