"""mechanical/L-1221 — live load reduction by tributary area, National Building Code of Canada 2025, 4.1.5.8."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition

CALC_ID = "mechanical/L-1221"
USES = ("general", "storage", "manufacturing", "retail", "garage", "footbridge", "assembly", "roof_minimum")


def _formula(v, ctx):
    warn_edition(ctx)
    load, area, use = v["live_load"], v["tributary_area"], v["use"]
    limit, factor = None, 1.0
    if v["element"] == "floor_slab":
        ctx.warn("no_reduction", "Floor slabs get no reduction, except transfer slabs that carry upper floors.")
    elif use == "roof_minimum":
        ctx.warn("no_reduction", "Roofs designed for the minimum roof load get no reduction.")
    elif use == "assembly" and load < 4.8:
        ctx.warn("no_reduction", "Assembly areas with a live load below 4.8 kPa get no reduction.")
    else:
        base, share, limit = (0.3, 9.8, 20.0) if use == "general" else (0.5, 20.0, 80.0)
        if area > limit:
            factor = base + sqrt(share / area)
        else:
            ctx.warn("area_too_small", f"The tributary area is not above {limit:g} m²: no reduction.")
    out = {
        "reduced_live_load": factor * load,
        "reduction_factor": factor,
        "member_load": factor * load * area,
    }
    if limit is not None:
        out["area_limit"] = limit
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Live load reduction by tributary area (NBC Canada 2025)",
        version="1.0.0",
        summary="Reduced live load of a beam, column or transfer slab in Canada from its tributary area and the use of the floor, to the National Building Code 2025.",
        keywords=(
            "NBCC 2025 live load reduction",
            "tributary area reduction factor Canada",
            "0.3 + sqrt(9.8/B)",
            "column live load Canada",
            "加拿大活荷载折减",
            "从属面积折减 加拿大",
        ),
        inputs=(
            Param(
                "live_load",
                "Specified uniform live load of the use, from Table 4.1.5.3. of the code.",
                unit="kPa",
                symbol="L_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tributary_area",
                "Tributary area of the member for this use; for several floors, the sum.",
                unit="m^2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "use",
                "Use of the area. General covers offices, dwellings and every use that is not listed.",
                kind="choice",
                choices=USES,
            ),
            Param(
                "element",
                "Element: member (beam, column, wall, footing), transfer slab, or ordinary floor slab.",
                kind="choice",
                choices=("member", "transfer_slab", "floor_slab"),
                default="member",
                default_reason="Beams and columns.",
            ),
        ),
        outputs=(
            Output("reduced_live_load", "Reduced live load.", "kPa", "L"),
            Output("reduction_factor", "Factor on the specified live load.", "1", "r"),
            Output("member_load", "Live load of the member from the tributary area.", "kN", "P_L"),
            Output("area_limit", "Area above which the reduction starts.", "m^2", "A_0", True),
        ),
        formulas=(
            "general: r = 0.3 + √(9.8/A) for A > 20 m²",
            "assembly ≥ 4.8 kPa, storage, manufacturing, retail, garage, footbridge: r = 0.5 + √(20/A) for A > 80 m²",
            "assembly < 4.8 kPa, minimum roof load, floor slabs: r = 1",
            "L = r L_0, P_L = L A",
        ),
        assumptions=("The tributary area holds one kind of use.",),
        limitations=(
            "For a member that carries areas of both kinds, calculate each kind with its own area and add the loads.",
            "The table of live loads is not included; give the load yourself.",
        ),
        sources=(nbc("4.1.5.3, 4.1.5.8", "Variation of the live load with tributary area."),),
        related=("mechanical/L-1205", "mechanical/L-1206", "mechanical/L-1207", "mechanical/L-1010"),
        formula=_formula,
    )
)
