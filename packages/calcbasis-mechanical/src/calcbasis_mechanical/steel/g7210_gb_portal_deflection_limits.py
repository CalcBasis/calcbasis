"""mechanical/G-7210 — deflection limits of a portal frame building, GB 51022 clause 3.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7210"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

DRIFT = {
    "no_crane_light_wall": 60.0,
    "no_crane_masonry_wall": 240.0,
    "crane_with_cab": 400.0,
    "crane_floor_operated": 180.0,
    "mezzanine": 250.0,
}
BEAM = {
    "rafter_light_roof": 180.0,
    "rafter_with_ceiling": 240.0,
    "rafter_with_hung_crane": 400.0,
    "mezzanine_main_beam": 400.0,
    "mezzanine_joist": 250.0,
    "purlin_light_roof": 150.0,
    "purlin_with_ceiling": 240.0,
    "roof_sheet": 150.0,
    "wall_sheet": 100.0,
    "wind_column": 250.0,
    "girt_light_wall": 100.0,
    "girt_masonry_wall": 180.0,
}


def _formula(v, ctx):
    out = {}
    if v["column_height"] is not None:
        limit = v["column_height"] / DRIFT[v["drift_case"]]
        out["drift_limit"] = limit
        if v["drift"] is not None:
            out["drift_use"] = v["drift"] / limit
            if out["drift_use"] > 1.0:
                ctx.warn("drift_too_large", f"The drift is above the limit of {limit:.1f} mm.")
    if v["span"] is not None:
        span = v["span"] * (2.0 if v["cantilever"] == "yes" else 1.0)
        limit = span / BEAM[v["member"]]
        if v["member"] == "girt_masonry_wall":
            limit = min(limit, 50.0)
        out["deflection_limit"] = limit
        if v["deflection"] is not None:
            out["deflection_use"] = v["deflection"] / limit
            if out["deflection_use"] > 1.0:
                ctx.warn("deflection_too_large", f"The deflection is above the limit of {limit:.1f} mm.")
    if not out:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: enter a column height or a span. No result is returned.",
            hint="The column height gives the drift limit, the span gives the deflection limit.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drift and deflection limits of a portal frame building (GB 51022)",
        version="1.0.0",
        summary="Limits for the drift of the column top and for the deflection of rafters, purlins, girts and sheeting of a light gabled frame building, GB 51022-2015 clause 3.3.",
        keywords=(
            "GB 51022 3.3",
            "portal frame drift limit",
            "gabled frame rafter deflection limit",
            "purlin deflection limit",
            "crane building column drift",
            "门式刚架 柱顶位移限值",
            "门式刚架 挠度限值",
            "檩条挠度限值",
            "墙梁挠度",
            "斜梁挠度",
        ),
        inputs=(
            Param(
                "column_height",
                "Height of the frame column, or of the column at the mezzanine.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "drift_case",
                "Wall and crane of the building.",
                kind="choice",
                choices=(
                    "no_crane_light_wall",
                    "no_crane_masonry_wall",
                    "crane_with_cab",
                    "crane_floor_operated",
                    "mezzanine",
                ),
                default="no_crane_light_wall",
                default_reason="Light steel walls and no crane.",
            ),
            Param(
                "drift",
                "Drift of the column top under wind or frequent earthquake, characteristic values.",
                unit="mm",
                symbol="u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "span",
                "Span of the member. For a rafter the full span of the frame, for a cantilever its length.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "member",
                "Member and what it carries.",
                kind="choice",
                choices=(
                    "rafter_light_roof",
                    "rafter_with_ceiling",
                    "rafter_with_hung_crane",
                    "mezzanine_main_beam",
                    "mezzanine_joist",
                    "purlin_light_roof",
                    "purlin_with_ceiling",
                    "roof_sheet",
                    "wall_sheet",
                    "wind_column",
                    "girt_light_wall",
                    "girt_masonry_wall",
                ),
                default="rafter_light_roof",
                default_reason="Rafter under steel sheeting and cold-formed purlins.",
            ),
            Param(
                "cantilever",
                "yes for a cantilever.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Member supported at both ends.",
            ),
            Param("deflection", "Deflection of the member.", unit="mm", symbol="v", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("drift_limit", "Largest drift of the column top.", "mm", "[u]"),
            Output("drift_use", "Drift over its limit.", "1", "u/[u]"),
            Output("deflection_limit", "Largest deflection.", "mm", "[v]"),
            Output("deflection_use", "Deflection over its limit.", "1", "v/[v]"),
        ),
        formulas=(
            "[u] = h/n_u, with n_u from the wall and crane",
            "[v] = L/n_v, with n_v from the member",
            "cantilever: [v] = 2·L/n_v",
            "girt of a masonry wall: [v] = min(L/180, 50 mm)",
        ),
        assumptions=("The limits are read from the two short tables of clause 3.3.",),
        limitations=(
            "The change of roof slope from drift and deflection may not exceed a third of the design slope. That check is not made here.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames (门式刚架轻型房屋钢结构技术规范)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="3.3.1 and 3.3.2",
                note="Drift and deflection limits of light gabled frame buildings. Method cited; text not reproduced. Text read from yuanlin8.com and the formulas from the images of a public online copy on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-8001",
            "mechanical/G-8002",
            "mechanical/G-7208",
        ),
        formula=_formula,
    )
)
