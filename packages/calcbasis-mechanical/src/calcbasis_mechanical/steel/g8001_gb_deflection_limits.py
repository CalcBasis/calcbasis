"""mechanical/G-8001 — GB 50017 allowable deflections of flexural members (Annex B.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8001"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Annex B.1.1 and B.1.2, Table B.1.1 and its notes 1 to 4",
    note="Allowable deflection [v_T] under characteristic permanent plus variable load (less any camber) and "
    "[v_Q] under characteristic variable load. Crane girders and trusses (one largest crane, self-weight): "
    "manual and single-girder cranes l/500, light duty l/750, medium l/900, heavy l/1000, times 0.9 for spans "
    "over 12 m. Hoist track beams l/400. Platform beams with heavy rails (≥ 38 kg/m) l/600, light rails "
    "(≤ 24 kg/m) l/400. Floor and roof: main beams or trusses l/400 and l/500; beams carrying only profiled "
    "metal roofing and cold-formed purlins l/180; with a suspended ceiling l/240; secondary beams under "
    "plastered ceilings l/250 and l/350; other beams l/250 and l/300; purlins under profiled metal roofing "
    "l/150, other roofing l/200, with a ceiling l/240; platform plates l/150. Wall framing ([v_Q], wind "
    "without gust factor): columns l/400 (l/300 with ductile cladding or flexible connections), wind trusses "
    "l/1000 (l/800), girts for masonry l/300, profiled metal sheeting l/100, other cladding l/200, glazed "
    "girts l/200 and l/200. l is the span, twice the overhang for cantilevers. B.1.2: braking structures of "
    "crane girders in workshops with A7 or A8 cranes, under one crane's horizontal load, l/2200. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-20.",
)

# case: (k_T or None, k_Q or None, crane girder for the 0.9 factor, k_Q with ductile cladding or None)
CASES: dict[str, tuple[float | None, float | None, bool, float | None]] = {
    "crane_girder_manual_or_single_girder": (500.0, None, True, None),
    "crane_girder_light_duty": (750.0, None, True, None),
    "crane_girder_medium_duty": (900.0, None, True, None),
    "crane_girder_heavy_duty": (1000.0, None, True, None),
    "hoist_track_beam": (400.0, None, False, None),
    "platform_beam_heavy_rail": (600.0, None, False, None),
    "platform_beam_light_rail": (400.0, None, False, None),
    "main_beam_or_truss": (400.0, 500.0, False, None),
    "beam_profiled_roofing_only": (180.0, None, False, None),
    "beam_with_suspended_ceiling": (240.0, None, False, None),
    "secondary_beam_plastered_ceiling": (250.0, 350.0, False, None),
    "other_beam": (250.0, 300.0, False, None),
    "purlin_profiled_metal_roofing": (150.0, None, False, None),
    "purlin_other_roofing": (200.0, None, False, None),
    "purlin_with_ceiling": (240.0, None, False, None),
    "platform_plate": (150.0, None, False, None),
    "wall_column_horizontal": (None, 400.0, False, 300.0),
    "wind_truss_horizontal": (None, 1000.0, False, 800.0),
    "girt_masonry_wall": (None, 300.0, False, None),
    "girt_profiled_metal_sheeting": (None, 100.0, False, None),
    "girt_other_cladding": (None, 200.0, False, None),
    "girt_with_glazing": (200.0, 200.0, False, None),
    "crane_braking_structure_a7_a8": (2200.0, None, False, None),
}


def limits(case: str, span: float, ductile_cladding: bool = False) -> tuple[float | None, float | None]:
    """Allowable [v_T] and [v_Q] for the case; span already doubled for cantilevers."""
    k_t, k_q, crane, k_q_ductile = CASES[case]
    v_t = None if k_t is None else span / k_t * (0.9 if crane and span > 12000.0 else 1.0)
    if ductile_cladding and k_q_ductile is not None:
        k_q = k_q_ductile
    v_q = None if k_q is None else span / k_q
    return v_t, v_q


def _formula(v, ctx):
    case = v["case"]
    k_t, k_q, crane, k_q_ductile = CASES[case]
    ductile = v["ductile_cladding"] == "yes"
    if ductile and k_q_ductile is None:
        raise CalcError(
            "invalid_value",
            "The relaxed limit for ductile cladding applies to wall columns and wind trusses only.",
            hint="Set ductile_cladding to no for this case.",
        )
    cantilever = v["cantilever"] == "yes"
    span = v["span"] * (2.0 if cantilever else 1.0)
    v_t, v_q = limits(case, span, ductile)
    out: dict[str, float] = {"design_span": span}
    if v_t is not None:
        out["allowable_total"] = v_t
        out["total_denominator"] = span / v_t
        if crane and span > 12000.0:
            ctx.warn("long_crane_girder", "The crane girder spans more than 12 m; [v_T] is multiplied by 0.9.")
    if v_q is not None:
        out["allowable_variable"] = v_q
        out["variable_denominator"] = span / v_q
    camber = v["camber"] or 0.0
    if v["total_deflection"] is not None:
        if v_t is None:
            raise CalcError(
                "invalid_value",
                "Table B.1.1 gives no [v_T] for this case.",
                hint="Enter variable_deflection instead; wall framing is checked under variable load only.",
            )
        net = v["total_deflection"] - camber
        out["net_total_deflection"] = net
        out["total_utilisation"] = net / v_t
        if net > v_t * (1.0 + 1e-12):
            ctx.warn("limit_exceeded", "The total deflection less camber exceeds [v_T].")
    elif v["camber"] is not None:
        ctx.warn("camber_unused", "A camber is subtracted from the total deflection only; none was entered.")
    if v["variable_deflection"] is not None:
        if v_q is None:
            raise CalcError(
                "invalid_value",
                "Table B.1.1 gives no [v_Q] for this case.",
                hint="Enter total_deflection instead.",
            )
        out["variable_utilisation"] = v["variable_deflection"] / v_q
        if v["variable_deflection"] > v_q * (1.0 + 1e-12):
            ctx.warn("limit_exceeded", "The deflection under variable load exceeds [v_Q].")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable deflections of flexural members (GB 50017)",
        version="1.0.0",
        summary=(
            "Allowable deflections [v_T] and [v_Q] of crane girders, platform beams, floor and roof beams, "
            "purlins and wall framing per GB 50017 Annex B.1, with a check of given deflections."
        ),
        keywords=(
            "GB 50017 deflection limit beam",
            "crane girder deflection l/1000 l/900",
            "floor beam deflection l/400 l/500",
            "purlin deflection limit l/150 l/200",
            "受弯构件挠度容许值",
            "吊车梁挠度限值",
            "楼盖梁 挠度 l/400",
            "檩条 墙梁 挠度限值",
        ),
        inputs=(
            Param("case", "Member and use of Table B.1.1 (or B.1.2).", kind="choice", choices=tuple(CASES)),
            Param("span", "Span l, or the overhang of a cantilever.", unit="mm", symbol="l", **_POS),
            Param(
                "cantilever",
                "Cantilever or overhanging beam (l is taken as twice the overhang, note 1).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Most members are spans between supports.",
            ),
            Param(
                "ductile_cladding",
                "Wall of ductile material or flexibly connected (note 4; wall columns and wind trusses only).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The tabulated value applies unless note 4 is invoked.",
            ),
            Param(
                "total_deflection",
                "Deflection under characteristic permanent plus variable load.",
                unit="mm",
                symbol="v_T",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "variable_deflection",
                "Deflection under characteristic variable load.",
                unit="mm",
                symbol="v_Q",
                required=False,
                hard_min=0.0,
            ),
            Param("camber", "Camber, subtracted from the total deflection.", unit="mm", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_span", "Span used for the limit (twice the overhang for cantilevers).", "mm", "l"),
            Output("allowable_total", "Allowable deflection under permanent plus variable load.", "mm", "[v_T]"),
            Output("total_denominator", "Span divided by [v_T].", "1", "l/[v_T]"),
            Output("allowable_variable", "Allowable deflection under variable load.", "mm", "[v_Q]"),
            Output("variable_denominator", "Span divided by [v_Q].", "1", "l/[v_Q]"),
            Output("net_total_deflection", "Total deflection less camber.", "mm", "v_T − camber"),
            Output("total_utilisation", "Net total deflection divided by [v_T].", "1"),
            Output("variable_utilisation", "Variable-load deflection divided by [v_Q].", "1"),
        ),
        formulas=(
            "[v_T] = l/k_T, [v_Q] = l/k_Q, with k from Table B.1.1 (B.1.2: l/2200)",
            "crane girders with l > 12 m: [v_T] = 0.9·l/k_T; cantilevers: l = 2·overhang",
        ),
        assumptions=(
            "Deflections are elastic values under characteristic loads; crane girders under self-weight and one "
            "largest crane.",
            "Wind on wall framing is taken without the gust factor, as the table says.",
        ),
        limitations=(
            "The standard allows the values to be adjusted from experience or special needs (3.4.1); that "
            "judgement is not made here.",
            "Displacement limits of whole structures (B.2) are in mechanical/G-8002.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-8002", "mechanical/G-8006"),
        formula=_formula,
    )
)
