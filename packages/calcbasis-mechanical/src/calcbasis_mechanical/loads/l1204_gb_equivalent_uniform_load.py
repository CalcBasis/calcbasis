"""mechanical/L-1204 — equivalent uniform live load of equipment on floors, GB 50009-2012 Annex C."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import gb50009

CALC_ID = "mechanical/L-1204"


def _need(v, names, why):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {why} needs {', '.join(missing)}.", hint=f"Give {', '.join(missing)}."
        )


def slab_width(bcx, bcy, span):
    """Effective width b of a one-way slab, C.0.5-1 to C.0.5-4."""
    if bcx >= bcy:
        return bcy + 0.7 * span if bcy <= 0.6 * span else 0.6 * bcy + 0.94 * span
    return 2.0 / 3.0 * bcy + 0.73 * span if bcy <= 2.2 * span else bcy


def _beam(v):
    _need(v, ("beam_spacing", "max_moment", "max_shear"), "a secondary beam")
    s, span = v["beam_spacing"], v["span"]
    qm, qv = 8.0 * v["max_moment"] / (s * span**2), 2.0 * v["max_shear"] / (s * span)
    return {"equivalent_load": max(qm, qv), "moment_equivalent": qm, "shear_equivalent": qv}


def _formula(v, ctx):
    if v["member"] == "secondary_beam":
        return _beam(v)
    _need(v, ("load", "contact_parallel", "contact_across", "slab_thickness"), "a slab")
    span = v["span"]
    spread = 2.0 * v["bedding_thickness"] + v["slab_thickness"]
    bcx, bcy = v["contact_parallel"] + spread, v["contact_across"] + spread
    if bcx > span:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the loaded length {bcx:g} m along the span is longer than the span.",
            hint="Annex C.0.5 covers b_cx up to the span; use the uniform load itself for longer contact areas.",
        )
    net = v["dynamic_factor"] * v["load"] - v["operating_load"] * v["contact_parallel"] * v["contact_across"]
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the operating load on the footprint is larger than the equipment load.",
            hint="Use the operating load for the whole floor; the equipment does not govern.",
        )
    if v["member"] == "one_way_slab":
        full = slab_width(bcx, bcy, span)
        moment = net * span / 4.0 * (1.0 - bcx / (2.0 * span))
        factor = 8.0
    else:
        x = v["support_distance"]
        if x is None:
            x = span - v["contact_parallel"] / 2.0
        if x > span:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the load is beyond the slab tip.", hint="Give x up to the span."
            )
        full = bcy + 2.0 * x
        moment, factor = net * x, 2.0
    half_1 = half_2 = full / 2.0
    if v["edge_distance"] is not None and v["edge_distance"] < half_1:
        half_1 = v["edge_distance"]
        ctx.warn("edge_reduction", "The load is near a free edge; the effective width was reduced (C.0.5-5).")
    if v["load_spacing"] is not None and v["load_spacing"] < full:
        half_2 = v["load_spacing"] / 2.0
        ctx.warn("neighbour_reduction", "A second load is near; the effective width was reduced (C.0.5-6).")
    width = half_1 + half_2
    return {
        "equivalent_load": factor * moment / (width * span**2),
        "effective_width": width,
        "full_width": full,
        "maximum_moment": moment,
        "net_load": net,
        "loaded_length": bcx,
        "loaded_width": bcy,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent uniform live load of equipment on a floor (GB 50009 Annex C)",
        version="1.0.0",
        summary="Uniform live load that gives the same moment as a machine or stacked goods on a one-way slab, a cantilever slab or a secondary beam, with the effective width of GB 50009-2012 Annex C, free edges and neighbouring loads.",
        keywords=(
            "GB 50009",
            "equivalent uniform load",
            "equipment load on floor",
            "effective width",
            "industrial floor live load",
            "Annex C",
            "等效均布活荷载",
            "设备荷载等效",
            "有效分布宽度",
            "工业建筑楼面活荷载",
            "局部荷载",
        ),
        inputs=(
            Param(
                "member",
                "one_way_slab (simply supported), cantilever_slab, or secondary_beam (from its largest moment and shear).",
                kind="choice",
                choices=("one_way_slab", "cantilever_slab", "secondary_beam"),
            ),
            Param(
                "span",
                "Span of the slab or beam; length of a cantilever.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Weight of the equipment on this contact area.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_parallel",
                "Contact width parallel to the slab span.",
                unit="m",
                symbol="b_tx",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_across",
                "Contact width across the slab span.",
                unit="m",
                symbol="b_ty",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slab_thickness",
                "Slab thickness.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bedding_thickness",
                "Thickness of the screed or bedding under the load.",
                unit="m",
                symbol="s",
                default=0.0,
                default_reason="No screed, on the safe side.",
                hard_min=0.0,
            ),
            Param(
                "dynamic_factor",
                "Dynamic factor on the equipment load (mechanical/L-1217).",
                symbol="μ_d",
                hard_min=1.0,
                default=1.0,
                default_reason="Static load.",
            ),
            Param(
                "operating_load",
                "Uniform operating load of the floor; its part under the equipment is deducted.",
                unit="kN/m^2",
                symbol="q_o",
                default=0.0,
                default_reason="Nothing deducted.",
                hard_min=0.0,
            ),
            Param(
                "edge_distance",
                "Distance from the load centre to the free edge of the slab.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_spacing",
                "Centre distance to an equal load beside it, across the span.",
                unit="m",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support_distance",
                "Cantilever: distance from the load centre to the support. Default: load at the tip.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_spacing",
                "Secondary beam: spacing of the beams.",
                unit="m",
                symbol="s_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "max_moment",
                "Secondary beam: largest moment of the simply supported beam from the local loads.",
                unit="kN*m",
                symbol="M_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "max_shear",
                "Secondary beam: largest shear of the simply supported beam from the local loads.",
                unit="kN",
                symbol="V_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_load", "Equivalent uniform live load.", "kN/m^2", "q_e"),
            Output("effective_width", "Effective width of the slab, after reductions.", "m", "b'"),
            Output("full_width", "Effective width without a free edge or a second load.", "m", "b"),
            Output("maximum_moment", "Largest moment of the slab strip.", "kN*m", "M"),
            Output("net_load", "Load with the dynamic factor, less the operating load under it.", "kN", "F_n"),
            Output("loaded_length", "Loaded length along the span at the slab mid-plane.", "m", "b_cx"),
            Output("loaded_width", "Loaded width across the span at the slab mid-plane.", "m", "b_cy"),
            Output("moment_equivalent", "Secondary beam: uniform load with the same moment.", "kN/m^2", "q_eM"),
            Output("shear_equivalent", "Secondary beam: uniform load with the same shear.", "kN/m^2", "q_eV"),
        ),
        formulas=(
            "b_cx = b_tx + 2 s + h, b_cy = b_ty + 2 s + h",
            "b_cx ≥ b_cy: b = b_cy + 0.7 l (b_cy ≤ 0.6 l), else 0.6 b_cy + 0.94 l",
            "b_cx < b_cy: b = 2/3 b_cy + 0.73 l (b_cy ≤ 2.2 l), else b_cy",
            "free edge d < b/2: b' = b/2 + d; second load e < b: b' = b/2 + e/2; cantilever: b = b_cy + 2 x",
            "F_n = μ_d F − q_o b_tx b_ty, M = F_n l/4 (1 − b_cx/(2 l)); cantilever: M = F_n x",
            "q_e = 8 M/(b' l²); cantilever: q_e = 2 M/(b' l²)",
            "secondary beam: q_e = max(8 M_max/(s_b l²), 2 V_max/(s_b l))",
        ),
        assumptions=(
            "The load stands at midspan of the one-way slab, spread evenly over b_cx.",
            "A free edge and a second load on the other side reduce the two halves of the width separately.",
            "Continuous slabs and beams are taken as single spans, as C.0.2 allows.",
        ),
        limitations=(
            "For the cantilever the code gives only the effective width; q_e there equates the support moment.",
            "Two-way slabs (C.0.6) are not covered: compare the largest moment of a slab on four edges.",
            "For a secondary beam, include the load from the adjoining slabs in the moment and shear (C.0.7).",
            "GB 55001-2021 sets least live loads that also apply.",
        ),
        sources=(
            gb50009(
                "Annex C, C.0.1 to C.0.7, formulas (C.0.4-1), (C.0.5-1) to (C.0.5-7), (C.0.7-1), (C.0.7-2)",
                "Effective width of one-way and cantilever slabs, and uniform loads that match the largest moment and shear.",
            ),
        ),
        related=(
            "mechanical/L-1217",
            "mechanical/L-1202",
        ),
        formula=_formula,
    )
)
