"""mechanical/G-7501 — GB 50017 effective width of the concrete flange of a composite beam."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7501"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.1.2, expression (14.1.2)",
    note="b_e = b_0 + b_1 + b_2 at midspan and at interior supports. b_0 is the width of the top of the haunch "
    "(taken at 45° when the haunch is flatter), the top flange width when there is no haunch, or the "
    "transverse stud spacing when the slab does not bear directly on the beam (0 for one row). b_1 and b_2, "
    "the outer and inner slab widths, are each 1/6 of the equivalent span l_e, b_1 not more than the actual "
    "overhang S_1 and b_2 not more than half the clear distance S_0 to the next beam flange or haunch. "
    "l_e is the span of a simply supported beam; for a continuous beam 0.6·l in the sagging region of an "
    "interior span, 0.8·l in that of an end span, and 20 % of the sum of the two adjacent spans in the "
    "hogging region over a support. Method cited; text not reproduced. Checked against a public online "
    "copy of the text of GB 50017-2017 on 2026-12-19.",
)

# equivalent span as a multiple of the span (or of the sum of two spans for the hogging region)
REGIONS = {"simple": 1.0, "interior_span_sagging": 0.6, "end_span_sagging": 0.8, "support_hogging": 0.2}
POSITIONS = ("interior", "edge")


def equivalent_span(region: str, span: float, adjacent_span: float | None) -> float:
    if region == "support_hogging":
        return REGIONS[region] * (span + adjacent_span)
    return REGIONS[region] * span


def _formula(v, ctx):
    region, position = v["region"], v["beam_position"]
    if (region == "support_hogging") != (v["adjacent_span"] is not None):
        raise CalcError(
            "invalid_value",
            "The adjacent span is needed for the hogging region over a support, and only there.",
            hint="Enter adjacent_span with region support_hogging; leave it out otherwise.",
        )
    if (position == "edge") != (v["overhang"] is not None):
        raise CalcError(
            "invalid_value",
            "The overhang is needed for an edge beam, and only there.",
            hint="Enter overhang (the actual width of slab outside the beam) with beam_position edge.",
        )
    le = equivalent_span(region, v["span"], v["adjacent_span"])
    inner = min(le / 6.0, v["clear_spacing"] / 2.0)
    outer = inner if position == "interior" else min(le / 6.0, v["overhang"])
    return {
        "equivalent_span": le,
        "outer_width": outer,
        "inner_width": inner,
        "effective_width": v["top_width"] + outer + inner,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of the concrete flange of a composite beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective width of the concrete slab acting with a steel beam per GB 50017 clause 14.1.2, for "
            "simply supported and continuous beams, interior and edge beams."
        ),
        keywords=(
            "GB 50017 composite beam effective width",
            "concrete flange effective width steel beam",
            "composite beam slab width equivalent span",
            "shear lag slab composite",
            "组合梁 有效宽度",
            "混凝土翼板有效宽度",
            "钢-混凝土组合梁 翼板计算宽度",
            "等效跨径",
        ),
        inputs=(
            Param(
                "region",
                "Simply supported beam, or the region of a continuous beam.",
                kind="choice",
                choices=tuple(REGIONS),
            ),
            Param(
                "beam_position", "Interior beam (slab on both sides) or edge beam.", kind="choice", choices=POSITIONS
            ),
            Param("span", "Span of the beam.", unit="mm", symbol="l", **_POS),
            Param(
                "adjacent_span",
                "Hogging region: the span on the other side of the support.",
                unit="mm",
                symbol="l_2",
                required=False,
                **_POS,
            ),
            Param(
                "top_width",
                "Width b_0: top of the haunch, top flange of the steel beam, or transverse stud spacing.",
                unit="mm",
                symbol="b_0",
                hard_min=0.0,
            ),
            Param(
                "clear_spacing",
                "Clear distance S_0 between the top flanges or haunches of adjacent beams.",
                unit="mm",
                symbol="S_0",
                **_POS,
            ),
            Param(
                "overhang",
                "Edge beam: actual width S_1 of slab outside b_0.",
                unit="mm",
                symbol="S_1",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width of the concrete flange.", "mm", "b_e"),
            Output("outer_width", "Slab width counted on the outer side.", "mm", "b_1"),
            Output("inner_width", "Slab width counted on the inner side.", "mm", "b_2"),
            Output("equivalent_span", "Equivalent span.", "mm", "l_e", intermediate=True),
        ),
        formulas=(
            "b_e = b_0 + b_1 + b_2",
            "b_1 = min(l_e/6, S_1), b_2 = min(l_e/6, S_0/2)",
            "l_e = l (simple), 0.6·l (interior span), 0.8·l (end span), 0.2·(l + l_2) (support)",
        ),
        assumptions=(
            "An interior beam has the same clear spacing on both sides, so both side widths equal b_2.",
            "The side widths are taken as l_e/6 whatever the position of the plastic neutral axis.",
        ),
        limitations=(
            "For strength checks of the section. Deflection and the effective widths of other codes are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-7506", "mechanical/G-7507", "mechanical/G-5008"),
        formula=_formula,
    )
)
