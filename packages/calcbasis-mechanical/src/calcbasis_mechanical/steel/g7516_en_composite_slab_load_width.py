"""mechanical/G-7516 — effective width of composite slabs under concentrated loads, EN 1994-1-1 9.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7516"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1994 = Source(
    title="EN 1994-1-1:2004, Eurocode 4: Design of composite steel and concrete structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="9.4.3(2) to (5), figure 9.4, expressions (9.1) to (9.4)",
    note="b_m = b_p + 2(h_c + h_f) (9.1), measured just above the ribs; for a line load perpendicular to the span "
    "b_p is the length of the load. If h_p/h ≤ 0.6: for bending and longitudinal shear b_em = b_m + 2L_p(1 − L_p/L) "
    "(simple and exterior spans, 9.2) or b_m + 1.33L_p(1 − L_p/L) (interior spans, 9.3); for vertical shear b_ev = "
    "b_m + L_p(1 − L_p/L) (9.4); each ≤ the slab width. Nominal transverse reinforcement of at least 0.2 % of the "
    "concrete above the ribs, over at least b_em, may be used without calculation if the characteristic imposed "
    "loads do not exceed 7.5 kN (concentrated) and 5.0 kN/m² (distributed). Method cited; text not reproduced. "
    "Checked against the text of EN 1994-1-1:2004 (BS EN copy with corrigendum) on 2026-12-20.",
)


def _formula(v, ctx):
    bp, hc, hf = v["load_width"], v["concrete_depth"], v["finish_thickness"]
    hp, span, lp = v["rib_height"], v["span"] * 1000.0, v["load_distance"]
    if lp > span / 2.0:
        raise CalcError(
            "invalid_value",
            "L_p is the distance from the load centre to the nearest support, so it cannot exceed half the span.",
            hint="Measure L_p to the nearer support.",
        )
    bm = bp + 2.0 * (hc + hf)
    out = {"distributed_width": bm}
    ratio = hp / (hp + hc)
    out["rib_ratio"] = ratio
    if ratio > 0.6:
        ctx.warn(
            "deep_ribs",
            "h_p/h exceeds 0.6, so the simplified widths (9.2) to (9.4) do not apply; a more exact analysis is needed.",
        )
    else:
        f = lp * (1.0 - lp / span)
        bem = bm + (2.0 if v["span_type"] == "simple_or_exterior" else 1.33) * f
        bev = bm + f
        width = v.get("slab_width")
        if width is not None:
            if bem > width or bev > width:
                ctx.warn("capped_at_slab_width", "An effective width was limited to the slab width.")
            bem, bev = min(bem, width), min(bev, width)
        out["bending_width"] = bem
        out["shear_width"] = bev
    out["minimum_transverse_area"] = 0.002 * hc * 1000.0
    pk, qk = v.get("point_load"), v.get("distributed_load")
    if pk is not None or qk is not None:
        ok = (pk is None or pk <= 7.5) and (qk is None or qk <= 5.0)
        out["nominal_reinforcement_sufficient"] = 1 if ok else 0
        if not ok:
            ctx.warn(
                "design_transverse_reinforcement",
                "The imposed load exceeds 7.5 kN or 5.0 kN/m²: find the transverse moments and reinforcement by "
                "EN 1992-1-1 (9.4.3(6)).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of composite slabs under concentrated point and line loads (EN 1994-1-1 9.4.3)",
        version="1.0.0",
        summary=(
            "Width over which a concentrated point or line load on a composite slab with profiled steel sheeting "
            "is distributed, by EN 1994-1-1 9.4.3: b_m just above the ribs (9.1), and, for ribs no deeper than 0.6h, "
            "the effective widths for bending and longitudinal shear (9.2, 9.3) and for vertical shear (9.4). Also "
            "checks whether nominal transverse reinforcement of 0.2 % is enough without calculation."
        ),
        keywords=(
            "EN 1994-1-1 9.4.3",
            "composite slab concentrated load",
            "effective width bem",
            "load distribution width",
            "point load on composite slab",
            "line load",
            "欧标",
            "组合楼板",
            "集中荷载",
            "有效宽度",
            "荷载分布宽度",
        ),
        inputs=(
            Param(
                "load_width",
                "Width b_p of the loaded area across the span, or the length of a line load perpendicular to the span.",
                unit="mm",
                symbol="b_p",
                **_POS,
            ),
            Param("concrete_depth", "Concrete thickness h_c above the ribs.", unit="mm", symbol="h_c", **_POS),
            Param(
                "finish_thickness",
                "Thickness h_f of finishes over the slab.",
                unit="mm",
                symbol="h_f",
                hard_min=0.0,
                default=0.0,
                default_reason="No finishes.",
            ),
            Param("rib_height", "Height h_p of the sheeting ribs.", unit="mm", symbol="h_p", **_POS),
            Param("span", "Span L of the slab.", unit="m", symbol="L", **_POS),
            Param(
                "load_distance",
                "Distance L_p from the centre of the load to the nearest support.",
                unit="mm",
                symbol="L_p",
                hard_min=0.0,
            ),
            Param(
                "span_type",
                "simple_or_exterior: simple span or exterior span of a continuous slab (9.2). interior: interior span "
                "(9.3).",
                kind="choice",
                choices=("simple_or_exterior", "interior"),
            ),
            Param(
                "slab_width", "Slab width, the upper limit of the widths. Optional.", unit="mm", required=False, **_POS
            ),
            Param(
                "point_load",
                "Characteristic imposed concentrated load, for the nominal reinforcement check. Optional.",
                unit="kN",
                symbol="Q_k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "distributed_load",
                "Characteristic imposed distributed load, for the nominal reinforcement check. Optional.",
                unit="kN/m**2",
                symbol="q_k",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("distributed_width", "b_m = b_p + 2(h_c + h_f) just above the ribs (9.1).", "mm", "b_m"),
            Output("rib_ratio", "h_p/h with h = h_p + h_c.", "1", "h_p/h"),
            Output(
                "bending_width", "Effective width b_em for bending and longitudinal shear (9.2 or 9.3).", "mm", "b_em"
            ),
            Output("shear_width", "Effective width b_ev for vertical shear (9.4).", "mm", "b_ev"),
            Output(
                "minimum_transverse_area",
                "Nominal transverse reinforcement, 0.2 % of the concrete above the ribs, per metre.",
                "mm**2/m",
                "A_s,min",
            ),
            Output(
                "nominal_reinforcement_sufficient",
                "1 if the imposed loads allow nominal reinforcement without calculation, 0 if not.",
                "1",
            ),
        ),
        formulas=(
            "b_m = b_p + 2(h_c + h_f) (9.1)",
            "b_em = b_m + 2L_p(1 − L_p/L) (9.2, simple or exterior span)",
            "b_em = b_m + 1.33L_p(1 − L_p/L) (9.3, interior span)",
            "b_ev = b_m + L_p(1 − L_p/L) (9.4); widths ≤ slab width; only if h_p/h ≤ 0.6",
            "A_s,min = 0.2 % of h_c; nominal if Q_k ≤ 7.5 kN and q_k ≤ 5.0 kN/m²",
        ),
        assumptions=(
            "h is taken as h_p + h_c, the overall depth of the slab.",
            "The minimum transverse area is per metre width, extending over at least b_em with anchorage beyond.",
        ),
        limitations=(
            "Punching shear (9.7.6) and the transverse moments for loads above the nominal limits are not covered.",
            "A more exact analysis may replace these widths (9.4.3(1)).",
        ),
        sources=(EN_1994,),
        related=("mechanical/G-7515", "mechanical/G-7509"),
        formula=_formula,
    )
)
