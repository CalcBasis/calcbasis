"""mechanical/L-1212 — construction and maintenance loads, GB 55001-2021 4.2.12, 4.2.13, 4.2.15."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import gb55001

CALC_ID = "mechanical/L-1212"
POINT = 1.0  # kN
BASEMENT_ROOF = 5.0  # kN/m²
SPACING = {"strength": 1.0, "overturning": 2.5}


def _formula(v, ctx):
    member = v["member"]
    out = {"combination_factor": 0.7, "frequent_factor": 0.5, "quasi_permanent_factor": 0.0}
    if member == "basement_roof":
        out["construction_load"] = BASEMENT_ROOF
        ctx.warn("site_loads", "Heavy vehicles or stockpiles on the basement roof must be checked with actual "
                 "loads in the construction plan (4.2.13).")  # fmt: skip
        return out
    out["point_load"] = POINT
    if member == "canopy":
        check = v["canopy_check"]
        s = SPACING[check]
        out["load_spacing"] = s
        if v["width"] is not None:
            out["number_of_loads"] = float(max(1, math.ceil(v["width"] / s - 1e-9)))
        if check == "overturning":
            ctx.warn("spacing_range", "4.2.12 allows 2.5 m to 3.0 m for overturning; 2.5 m is used.")
    ctx.warn("worst_position", "Place the 1.0 kN load at the most unfavourable position; light or wide members "
             "need actual checks or temporary boards and props (4.2.12).")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Construction and maintenance concentrated loads (GB 55001)",
        version="1.0.0",
        summary=(
            "Construction or maintenance point load of 1.0 kN at the worst position on roof slabs, purlins, "
            "eaves, cantilever canopies and small precast beams, one per 1.0 m of canopy width for strength or "
            "per 2.5–3.0 m for overturning, and 5.0 kN/m² on basement roofs (GB 55001-2021 4.2.12, 4.2.13)."
        ),
        keywords=(
            "GB 55001",
            "construction load",
            "maintenance load",
            "施工荷载",
            "检修荷载",
            "施工集中荷载",
            "挑檐",
            "雨篷",
            "地下室顶板施工荷载",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "member",
                "roof_member (slabs, purlins, small precast beams), canopy (eaves, cantilever "
                "canopies) or basement_roof.",
                kind="choice",
                choices=("roof_member", "canopy", "basement_roof"),
            ),  # fmt: skip
            Param(
                "canopy_check",
                "strength or overturning (canopies).",
                kind="choice",
                choices=("strength", "overturning"),
                default="strength",
                default_reason="Strength governs most canopy designs.",
            ),  # fmt: skip
            Param(
                "width",
                "Width of the eave or canopy along its edge.",
                unit="m",
                symbol="B",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("point_load", "Concentrated construction or maintenance load.", "kN", "P_k"),
            Output("construction_load", "Uniform construction load on basement roofs.", "kN/m^2", "q_c"),
            Output("load_spacing", "Spacing of point loads along the canopy.", "m", "s"),
            Output("number_of_loads", "Number of point loads on the width.", "1", "n"),
            Output("combination_factor", "Combination value factor.", "1", "ψ_c"),
            Output("frequent_factor", "Frequent value factor.", "1", "ψ_f"),
            Output("quasi_permanent_factor", "Quasi-permanent value factor.", "1", "ψ_q"),
        ),
        formulas=(
            "P_k = 1.0 kN; one per 1.0 m (strength) or 2.5–3.0 m (overturning) of canopy width",
            "q_c = 5.0 kN/m² on basement roofs; ψ_c = 0.7, ψ_f = 0.5, ψ_q = 0",
        ),  # fmt: skip
        assumptions=("Number of loads = width/spacing rounded up (one load per started spacing), at least one.",),
        limitations=("Loads from construction plant are project-specific.",),
        sources=(
            gb55001(
                "4.2.12, 4.2.13, 4.2.15",
                "Point load not less than 1.0 kN at the worst position on roof slabs, purlins, concrete eaves, "
                "cantilever canopies and small precast beams; canopies one load per 1.0 m of width for "
                "strength, per 2.5 m to 3.0 m for overturning; basement roof construction load not less than "
                "5.0 kN/m²; ψc 0.7, ψf 0.5, ψq 0.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1209",),
        formula=_formula,
    )
)
