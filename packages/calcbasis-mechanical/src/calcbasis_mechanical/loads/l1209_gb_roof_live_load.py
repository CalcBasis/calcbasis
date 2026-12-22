"""mechanical/L-1209 — roof uniform live loads and their ψ factors, GB 55001-2021 Table 4.2.8."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import gb50009, gb55001

CALC_ID = "mechanical/L-1209"
ROOF = {  # qk kN/m², ψc, ψf, ψq
    "inaccessible": (0.5, 0.7, 0.5, 0.0),
    "accessible": (2.0, 0.7, 0.5, 0.4),
    "roof_garden": (3.0, 0.7, 0.6, 0.5),
    "sports": (4.5, 0.7, 0.6, 0.4),
}


def _formula(v, ctx):
    q, pc, pf, pq = ROOF[v["roof_use"]]
    out = {"live_load": q, "combination_factor": pc, "frequent_factor": pf, "quasi_permanent_factor": pq}
    if v["roof_use"] == "inaccessible":
        ctx.warn("not_with_snow_wind", "GB 50009 5.3.3: the inaccessible-roof live load need not be combined with "
                 "snow or wind loads.")  # fmt: skip
    if v["roof_use"] == "roof_garden":
        ctx.warn("soil_excluded", "The roof garden live load excludes the weight of soil and planters (4.2.9).")
    if v["area"] is not None:
        out["total_load"] = q * v["area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof live load and ψ factors (GB 55001)",
        version="1.0.0",
        summary=(
            "Characteristic uniform live load on the horizontal projection of a roof with its combination, "
            "frequent and quasi-permanent factors by GB 55001-2021 Table 4.2.8: inaccessible 0.5, accessible "
            "2.0, roof garden 3.0 and roof sports ground 4.5 kN/m²."
        ),
        keywords=(
            "GB 55001",
            "roof live load",
            "accessible roof",
            "屋面活荷载",
            "上人屋面",
            "不上人屋面",
            "屋顶花园",
            "屋顶运动场",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "roof_use", "inaccessible, accessible, roof_garden or sports.", kind="choice", choices=tuple(ROOF)
            ),  # fmt: skip
            Param(
                "area",
                "Horizontal projected area, for the total load.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("live_load", "Characteristic roof live load.", "kN/m^2", "q_k"),
            Output("combination_factor", "Combination value factor.", "1", "ψ_c"),
            Output("frequent_factor", "Frequent value factor.", "1", "ψ_f"),
            Output("quasi_permanent_factor", "Quasi-permanent value factor.", "1", "ψ_q"),
            Output("total_load", "Live load on the area.", "kN", "q_k A"),
        ),
        formulas=("q_k = 0.5, 2.0, 3.0, 4.5 kN/m²; ψ_c = 0.7; ψ_f = 0.5, 0.5, 0.6, 0.6; ψ_q = 0, 0.4, 0.5, 0.4",),
        assumptions=("Values are the code minimums; larger construction or maintenance loads use actual values.",),
        limitations=(
            "An accessible roof used for other purposes takes the floor live load of that use (4.2.9).",
            "Ponding is prevented by detailing or taken from its possible depth (4.2.10); helipads are L-1216.",
        ),
        sources=(
            gb55001(
                "4.2.8, Table 4.2.8; 4.2.9",
                "Inaccessible 0.5 (ψc 0.7, ψf 0.5, ψq 0.0); accessible 2.0 (0.7, 0.5, 0.4); roof garden 3.0 "
                "(0.7, 0.6, 0.5); roof sports ground 4.5 (0.7, 0.6, 0.4) kN/m²; roof garden excludes soil.",
            ),  # fmt: skip
            gb50009("5.3.3", "The inaccessible-roof live load need not be combined with snow and wind loads."),
        ),
        related=("mechanical/L-5202", "mechanical/L-1216"),
        formula=_formula,
    )
)
