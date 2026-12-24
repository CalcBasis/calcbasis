"""mechanical/C-9606 — Shear between old and new concrete of a thickened footing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import positive

CALC_ID = "mechanical/C-9606"


def _formula(v, ctx):
    width, h0 = v["width"], v["effective_depth"]
    area = width * h0
    stress = 1000.0 * v["shear"] / area
    ft = min(CONCRETE[v["old_concrete"]][1], CONCRETE[v["new_concrete"]][1])
    plain = 0.4 * area / 1000.0
    result = {"shear_stress": stress, "plain_capacity": plain, "tensile_strength": ft}
    fy = min(STEEL[v["dowel_steel"]][1], 360.0)
    share = max((stress - 1.2 * ft) / (0.85 * fy), 0.24 * ft / fy)
    result["dowel_ratio_needed"] = 0.0 if stress <= 0.4 * (1.0 + 1e-9) else 100.0 * share
    given = [v[n] for n in ("dowel_diameter", "spacing_along", "spacing_across")]
    if all(x is None for x in given):
        capacity = plain
    elif any(x is None for x in given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: dowels need dowel_diameter, spacing_along and spacing_across.",
            hint="Leave out all three for a joint without dowels.",
        )
    else:
        size, along, across = given
        ratio = math.pi / 4.0 * size**2 / (along * across)
        capacity = (1.2 * ft + 0.85 * fy * ratio) * area / 1000.0
        result["dowel_ratio"] = 100.0 * ratio
        if ratio < 0.24 * ft / fy * (1.0 - 1e-9):
            ctx.warn(
                "few_dowels",
                f"The dowels are {100.0 * ratio:.3g} % of the joint. The formula is made for beams with at least {24.0 * ft / fy:.3g} % of ties.",
            )
    use = 100.0 * v["shear"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The joint is used to {use:.4g} %.")
    return {"utilization": use, "capacity": capacity, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Shear between old and new concrete of a thickened footing",
        version="1.0.0",
        summary="Shear stress in the joint between an old footing and the concrete that thickens it, and the dowels that the joint needs, to GB/T 50010, H.0.4.",
        keywords=(
            "interface shear",
            "thickened footing",
            "strengthening",
            "dowel",
            "old and new concrete",
            "composite",
            "shear friction",
            "post-installed rebar",
            "新旧混凝土结合面",
            "叠合面",
            "基础加厚",
            "加固",
            "植筋",
            "抗剪",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear in the section of the footing, as in a beam.", "kN", "V"),
            positive("width", "Width of the joint across the shear.", "mm", "b"),
            positive("effective_depth", "Effective depth of the thickened footing.", "mm", "h_0"),
            Param(
                "old_concrete",
                "Concrete of the old footing.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50"),
            ),
            Param(
                "new_concrete",
                "New concrete.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50"),
            ),
            positive(
                "dowel_diameter",
                "Diameter of the dowels across the joint. Leave it out for a joint without dowels.",
                "mm",
                "d",
                False,
            ),
            positive("spacing_along", "Spacing of the dowels along the shear.", "mm", "s", False),
            positive("spacing_across", "Spacing of the dowels across the shear.", "mm", "s_b", False),
            Param(
                "dowel_steel",
                "Steel of the dowels.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HPB300",
                default_reason="the weakest grade",
            ),
        ),
        outputs=(
            Output("utilization", "Shear over the capacity of the joint.", "percent", "η"),
            Output("capacity", "Shear that the joint carries.", "kN", "V_u"),
            Output("shear_stress", "Shear stress V/(b·h_0).", "MPa", "τ"),
            Output("plain_capacity", "Capacity without dowels.", "kN", "V_0"),
            Output("dowel_ratio", "Dowel area over the area of the joint.", "percent", "ρ_v"),
            Output("dowel_ratio_needed", "Dowel area that the shear needs.", "percent", "ρ_n"),
            Output("tensile_strength", "Smaller tensile strength of the two concretes.", "MPa", "f_t"),
        ),
        formulas=(
            "τ = V/(b·h_0)",
            "V_0 = 0.4 MPa·b·h_0, no dowels",
            "V_u = (1.2·f_t + 0.85·f_yv·ρ_v)·b·h_0, with dowels, ρ_v = π·d²/(4·s·s_b)",
            "ρ_n = max((τ − 1.2·f_t)/(0.85·f_yv), 0.24·f_t/f_yv), zero for τ ≤ 0.4 MPa",
        ),
        assumptions=(
            "The thickened footing bends as one body, like a beam cast in two steps.",
            "The old surface is roughened and clean. The code asks for a roughness of at least 4 mm for slabs and 6 mm for beams.",
            "The dowels are fully anchored on both sides of the joint.",
        ),
        limitations=(
            SCOPE,
            "The formula comes from beams with ties. For footings use it with care.",
            "The bond length of dowels that are glued in needs its own check (C-8706).",
            "The old footing already carries part of the load. The new concrete helps only for loads that come later, unless the old load is taken off first.",
            "Shrinkage of the new concrete pulls at the edges of the joint. Put dowels there.",
        ),
        sources=(gb50010("H.0.4 and 9.2.9", "Shear in the joint of members cast in two steps."),),
        related=(
            "mechanical/C-8706",
            "mechanical/C-9601",
            "mechanical/C-4105",
        ),
        formula=_formula,
    )
)
