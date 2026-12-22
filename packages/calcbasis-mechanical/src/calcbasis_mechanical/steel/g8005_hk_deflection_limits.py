"""mechanical/G-8005 — deflection and storey drift limits, Hong Kong steel code table 5.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8005"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# divisor of the span or height, and the absolute cap in mm
LIMITS = {
    "building_top_drift": (500.0, None),
    "storey_drift": (400.0, None),
    "beam_brittle_finish": (360.0, None),
    "beam_other": (200.0, None),
    "cantilever": (180.0, None),
    "truss": (200.0, None),
    "crane_girder_vertical": (600.0, None),
    "crane_girder_horizontal": (500.0, None),
    "composite_slab_imposed": (350.0, 20.0),
    "composite_slab_total": (250.0, None),
    "deck_construction": (180.0, 20.0),
    "deck_construction_with_ponding": (130.0, 30.0),
    "roof_cladding": (90.0, 30.0),
    "wall_cladding": (120.0, 30.0),
}

HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011 (2023 Edition), Buildings Department, Hong Kong",
    publisher="Buildings Department, HKSAR Government",
    license_status="method_cited",
    section="5.2, table 5.1; 5.3.4",
    note="Read from the PDF of the Buildings Department on 2026-12-22. Method cited; text not reproduced.",
)


def _formula(v, ctx):
    divisor, cap = LIMITS[v["element"]]
    by_ratio = v["length"] / divisor
    limit = by_ratio if cap is None else min(by_ratio, cap)
    out = {"limit": limit, "divisor": divisor}
    if cap is not None:
        out["cap"] = cap
        if by_ratio > cap:
            ctx.warn("cap_governs", f"The fixed limit of {cap:g} mm governs, not the span.")
    if v["deflection"] is not None:
        net = max(0.0, v["deflection"] - v["precamber"])
        out["net_deflection"] = net
        out["utilization"] = net / limit
        if net > 0.0:
            out["actual_divisor"] = v["length"] / net
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn("limit_exceeded", f"The deflection is {out['utilization']:.2f} times the limit.")
    if v["element"].endswith("drift"):
        ctx.warn(
            "check_finishes",
            "The code also asks for a check that cladding, curtain walls, partitions and finishes can follow the movement.",
        )
        if v["precamber"] > 0.0:
            ctx.warn("precamber_with_drift", "A precamber makes no sense for a horizontal drift.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and storey drift limits of steel buildings (Hong Kong steel code)",
        version="1.0.0",
        summary=(
            "Limit for the drift of a building or storey under wind, and for the deflection of beams, trusses, crane girders, "
            "composite slabs, decks and cladding by table 5.1 of the Hong Kong steel code, with a check of your value."
        ),
        keywords=(
            "interstorey drift limit wind",
            "storey height/400",
            "building drift height/500",
            "deflection limits Hong Kong steel code",
            "crane girder deflection span/600",
            "cladding deflection limit",
            "层间位移角 限值 风荷载",
            "香港 钢结构 挠度限值",
            "顶点位移 限值",
        ),
        inputs=(
            Param(
                "element",
                "building_top_drift and storey_drift: imposed and wind load. beam_brittle_finish, beam_other, cantilever: "
                "imposed load. composite_slab_total: total load and prop removal less the slab weight. The deck cases: during "
                "construction. roof_cladding: dead and wind load. wall_cladding: wind load.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "length", "Span, cantilever length, building height or storey height.", unit="mm", symbol="L", **_POS
            ),
            Param(
                "deflection",
                "Calculated deflection or drift. For a storey: the drift of that storey against the one below.",
                unit="mm",
                symbol="δ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "precamber",
                "Precamber, taken off the deflection.",
                unit="mm",
                symbol="δ_0",
                default=0.0,
                default_reason="No precamber.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("limit", "Greatest deflection or drift.", "mm", "δ_lim"),
            Output("utilization", "Deflection less precamber over the limit.", "1", "U"),
            Output("net_deflection", "Deflection less precamber.", "mm", "δ_net"),
            Output("actual_divisor", "Length over net deflection, to compare with the divisor.", "1", "L/δ_net"),
            Output("cap", "Fixed upper limit, where the table has one.", "mm", "δ_max"),
            Output("divisor", "Divisor of the length in the table.", "1", "n", intermediate=True),
        ),
        formulas=("δ_lim = min(L/n, δ_max)", "U = (δ − δ_0)/δ_lim"),
        assumptions=("The deflection is calculated for the load case named with the element.",),
        limitations=(
            "The limits are recommendations of the Hong Kong code for typical structures.",
            "The table has no number for purlins, sheeting rails, portal frames and crane columns: they must suit the "
            "cladding or the crane.",
            "Long spans need a vibration check as well.",
        ),
        sources=(HK,),
        related=("mechanical/G-8001", "mechanical/G-8002", "mechanical/G-8004", "mechanical/G-8006"),
        formula=_formula,
    )
)
