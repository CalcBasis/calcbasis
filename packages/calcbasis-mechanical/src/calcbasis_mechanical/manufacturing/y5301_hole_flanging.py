"""mechanical/Y-5301 — hole flanging: pilot hole, height and thinning of the edge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLANGING, MILEK, scope_error

CALC_ID = "mechanical/Y-5301"


def _formula(v, ctx):
    mean, thick, radius = v["collar_diameter"], v["thickness"], v["die_radius"]
    if (v["height"] is None) == (v["pilot_diameter"] is None):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give either the height or the pilot hole.", hint="Leave one of them out."
        )
    rho = radius + 0.5 * thick
    lowest = radius + thick
    corner = mean - (math.pi - 2.0) * rho  # hole when the collar ends with its radius
    if v["height"] is not None:
        height = v["height"]
        if height < lowest * (1.0 - 1e-12):
            raise scope_error(CALC_ID, "the collar ends within its radius.", "Use a height above r + t.")
        pilot = corner - 2.0 * (height - lowest)
        if pilot <= 0.0:
            raise scope_error(
                CALC_ID, "no metal is left for a pilot hole.", "Draw a cup first, then pierce and flange."
            )
    else:
        pilot = v["pilot_diameter"]
        height = lowest + 0.5 * (corner - pilot)
        if height < lowest * (1.0 - 1e-12):
            raise scope_error(CALC_ID, "the collar ends within its radius.", "Use a smaller hole or a smaller radius.")
    ratio = pilot / mean
    out = {
        "pilot": pilot,
        "collar_height": height,
        "coefficient": ratio,
        "edge_stretch": 100.0 * (1.0 / ratio - 1.0),
        "edge_strain": -math.log(ratio),
        "edge_thickness": thick * math.sqrt(ratio),
    }
    if v["limit_coefficient"] is not None:
        out["limit_use"] = v["limit_coefficient"] / ratio
        out["max_height"] = max(lowest + 0.5 * (corner - v["limit_coefficient"] * mean), 0.0)
        if out["limit_use"] > 1.0:
            ctx.warn("edge_cracks", "The hole is smaller than the limit allows: the edge cracks.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hole flanging: pilot hole, height and thinning of the edge",
        version="1.0.0",
        summary="Pilot hole for a collar of given height, or the height reached with a given hole, with the flanging coefficient, the stretch and the thickness of the edge.",
        keywords=(
            "hole flanging",
            "collar drawing",
            "pilot hole",
            "flanging coefficient",
            "翻边",
            "翻孔",
            "预制孔",
            "翻边系数",
        ),
        inputs=(
            Param(
                "collar_diameter",
                "Diameter of the collar at the middle of its wall.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "die_radius",
                "Radius between sheet and collar on the side of the die.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
            ),
            Param(
                "height",
                "Height of the collar over the far side of the sheet, with the thickness of the sheet; leave out to have it computed.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilot_diameter",
                "Diameter of the pilot hole; leave out to have it computed.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_coefficient",
                "Smallest flanging coefficient of the sheet and the way the hole is made.",
                symbol="k_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("pilot", "Diameter of the pilot hole.", "mm", "d_0"),
            Output("collar_height", "Height of the collar.", "mm", "H_c"),
            Output("coefficient", "Flanging coefficient.", "1", "k"),
            Output("edge_stretch", "Stretch of the edge of the hole.", "percent", "e"),
            Output("edge_strain", "True strain at the edge.", "1", "ε"),
            Output("edge_thickness", "Thickness of the edge after flanging.", "mm", "t_1"),
            Output("max_height", "Greatest height with the limiting coefficient.", "mm", "H_max"),
            Output("limit_use", "Limiting coefficient over coefficient.", "1", "u"),
        ),
        formulas=(
            "d_0 = D − 2·(H − r − t) − π·(r + t/2) + 2·(r + t/2)",
            "k = d_0/D, e = 1/k − 1, ε = ln(1/k)",
            "t_1 = t·√k",
        ),
        assumptions=(
            "The section unrolls like a bend: its middle line keeps its length.",
            "The edge of the hole is stretched along its circumference only, so width and thickness shrink alike.",
        ),
        limitations=(
            "The collar becomes a little higher when the edge is burred or the clearance squeezes the wall.",
            "The limit depends on the sheet and on the edge: drilled and reamed holes stretch further than punched ones.",
        ),
        sources=(
            FLANGING,
            MILEK,
        ),
        related=(
            "mechanical/Y-5206",
            "mechanical/Y-5107",
            "mechanical/Y-5001",
        ),
        formula=_formula,
    )
)
