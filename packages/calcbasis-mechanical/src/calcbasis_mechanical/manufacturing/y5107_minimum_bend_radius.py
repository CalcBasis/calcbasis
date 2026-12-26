"""mechanical/Y-5107 — minimum bend radius from the ductility of the sheet."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_SHEET, one_of

CALC_ID = "mechanical/Y-5107"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("fracture_strain", "area_reduction"))
    limit = v["fracture_strain"]
    if limit is None:
        limit = v["area_reduction"] / (1.0 - v["area_reduction"])
    thick = v["thickness"]
    radius = max(thick / 2.0 * (1.0 / limit - 1.0), 0.0)
    out = {"strain_limit": limit, "minimum_radius": radius, "minimum_ratio": radius / thick}
    if radius == 0.0:
        ctx.warn("folds_flat", "The sheet can be folded flat on itself.")
    if v["inside_radius"] is not None:
        out["outer_strain"] = 1.0 / (2.0 * v["inside_radius"] / thick + 1.0)
        out["strain_use"] = out["outer_strain"] / limit
        if out["strain_use"] > 1.0:
            ctx.warn("cracks", "The outside will crack at this radius.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum bend radius from the ductility of the sheet",
        version="1.0.0",
        summary="Smallest inside radius that a sheet stands without cracks from its strain at fracture or its reduction of area, and the strain of the outer fibre at a given radius.",
        keywords=(
            "minimum bend radius",
            "bend cracking",
            "reduction of area",
            "outer fibre strain",
            "最小弯曲半径",
            "弯曲开裂",
            "断面收缩率",
            "外层应变",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "fracture_strain",
                "Engineering strain of the outer fibre at which it cracks.",
                symbol="e_f",
                required=False,
                hard_max=5.0,
                hard_min=0.0001,
            ),
            Param(
                "area_reduction",
                "Reduction of area in the tensile test.",
                symbol="q",
                required=False,
                hard_max=0.99,
                hard_min=0.0001,
            ),
            Param("inside_radius", "Inside radius planned.", unit="mm", symbol="R", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("strain_limit", "Engineering strain of the outer fibre at the limit.", "1", "e_f"),
            Output("minimum_radius", "Smallest inside radius.", "mm", "R_min"),
            Output("minimum_ratio", "The same over the thickness.", "1", "r_min"),
            Output("outer_strain", "Strain of the outer fibre at the radius planned.", "1", "e"),
            Output("strain_use", "Strain over the limit.", "1", "u_e"),
        ),
        formulas=(
            "e = 1/(2·R/t + 1)",
            "R_min = t/2·(1/e_f − 1)",
            "e_f = q/(1 − q)",
        ),
        assumptions=(
            "The neutral line lies in the middle of the sheet.",
            "The outer fibre cracks at the same true strain as the neck of the tensile test.",
        ),
        limitations=(
            "Bends along the rolling direction, burrs on the outside and cold-worked edges crack earlier.",
            "The total elongation of a tensile test is not the strain at fracture; using it is on the safe side.",
            "Design codes set larger radii for structural steel and pressure parts.",
        ),
        sources=(MIT_SHEET,),
        related=(
            "mechanical/Y-5108",
            "mechanical/Y-5110",
            "mechanical/Y-5104",
        ),
        formula=_formula,
    )
)
