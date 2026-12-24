"""mechanical/R-4109 — Main points of the axial force and moment curve of a column (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    weak_concrete,
)
from ._column import (
    BAR_GRADE,
    COVERS,
    SECTION,
    SEISMIC,
    section_of,
)

CALC_ID = "mechanical/R-4109"


def _formula(v, ctx):
    part = section_of(v, CALC_ID)
    gamma = v["seismic_factor"]
    far = v["far_steel"]
    near = v["near_steel"] if v["near_steel"] is not None else far
    squash = part.force(part.last, far, near)
    balance = part.force(part.limit, far, near)
    result = {
        "squash_load": squash / gamma / 1000.0,
        "squash_moment": part.moment(part.last, far, near) / gamma / 1e6,
        "balanced_force": balance / gamma / 1000.0,
        "balanced_moment": part.moment(part.limit, far, near) / gamma / 1e6,
        "balanced_depth": part.limit,
        "whole_depth_force": part.force(part.h, far, near) / gamma / 1000.0,
        "whole_depth_moment": part.moment(part.h, far, near) / gamma / 1e6,
    }
    if balance >= 0.0:
        result["bending_moment"] = part.strength(0.0, far, near)[0] / gamma / 1e6
    else:
        ctx.warn(
            "no_balance", "The far bars are so many that the section crushes before they yield, also without a force."
        )
        result["bending_moment"] = part.strength(0.0, far, near)[0] / gamma / 1e6
    if v["force"] is not None:
        found = part.strength(gamma * v["force"] * 1000.0, far, near)
        if found is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the force is above {squash / gamma / 1000.0:.4g} kN, the end of the curve.",
                hint="Use a larger section or more bars.",
            )
        result["moment_at_force"] = found[0] / gamma / 1e6
        if found[1] is not None:
            result.update({"block_depth": min(found[1], part.h), "far_stress": part.far_stress(found[1])})
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Main points of the axial force and moment curve of a column (GB/T 50010)",
        version="1.0.0",
        summary="Points of the strength curve of a rectangular concrete column: compression alone, balance, bending alone, and the moment at any force, to GB/T 50010, 6.2.17.",
        keywords=(
            "interaction diagram",
            "N-M curve",
            "balanced failure",
            "pure bending",
            "column strength curve",
            "N-M相关曲线",
            "界限破坏",
            "轴力弯矩",
            "柱承载力曲线",
            "GB 50010",
        ),
        inputs=(
            *SECTION,
            *COVERS,
            CONCRETE_GRADE,
            BAR_GRADE,
            positive("far_steel", "Bars at the face that the moment pulls.", "mm**2", "A_s"),
            positive("near_steel", "Bars at the other face. Left out: the same as far_steel.", "mm**2", "A'_s", False),
            not_negative("force", "Axial force at which the moment is wanted.", "kN", "N", False),
            SEISMIC,
        ),
        outputs=(
            Output("squash_load", "Force at the top of the curve, where all bars yield in compression.", "kN", "N_0"),
            Output("squash_moment", "Moment that belongs to it, 0 for equal bars.", "kN*m", "M_0"),
            Output("whole_depth_force", "Force at which the stress block reaches the far edge.", "kN", "N_h"),
            Output("whole_depth_moment", "Moment that belongs to it.", "kN*m", "M_h"),
            Output("balanced_force", "Force at which the far bars just yield as the concrete crushes.", "kN", "N_b"),
            Output("balanced_moment", "Moment that belongs to it, near the largest one.", "kN*m", "M_b"),
            Output("balanced_depth", "Depth of the stress block at balance.", "mm", "x_b"),
            Output("bending_moment", "Moment without a force.", "kN*m", "M_p"),
            Output("moment_at_force", "Moment at the given force.", "kN*m", "M_N"),
            Output(
                "block_depth",
                "Depth of the stress block at the given force. Left out where the near bars do not yield.",
                "mm",
                "x",
            ),
            Output("far_stress", "Stress of the far bars at the given force, tension positive.", "MPa", "σ_s"),
        ),
        formulas=(
            "N = α_1·f_c·b·x + f'_y·A'_s − σ_s·A_s",
            "M = α_1·f_c·b·x·(h − x)/2 + f'_y·A'_s·(h/2 − a'_s) + σ_s·A_s·(h/2 − a_s)",
            "N_b, M_b at x = x_b = ξ_b·h_0; N_h, M_h at x = h",
            "N_0 = α_1·f_c·b·h + f'_y·(A_s + A'_s)",
            "σ_s = f_y for x ≤ x_b, else E_s·ε_cu·(β_1·h_0/x − 1), between −f'_y and f_y; the concrete counts up to x = h",
            "x < 2·a'_s: M = f_y·A_s·(h_0 − a'_s) + N·(h/2 − a'_s)",
            "with an earthquake all values are divided by γ_RE",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The compressed concrete carries an equal stress over the depth x.",
        ),
        limitations=(
            SCOPE,
            "The moments are about the middle of the section. The moment of the load has to be raised by N·e_a before it is compared with the curve (6.2.5).",
            "Bars at the other two faces are not counted.",
            "The factor 0.9 and the buckling factor of R-4001 limit the top of the curve as well.",
            "The stress of the far bars follows from the strain, equation 6.2.8-1. Tables made with the shorter linear formula 6.2.8-3 differ a little for small eccentricity.",
        ),
        sources=(
            gb50010("6.2.17, 6.2.7, 6.2.8, 6.2.14", "Equilibrium of the section, balance and stress of the bars."),
            gb50010("Table 11.1.6", "Factor for an earthquake."),
        ),
        related=(
            "mechanical/R-4104",
            "mechanical/R-4105",
        ),
        formula=_formula,
    )
)
