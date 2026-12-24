"""mechanical/C-5404 — Slab against ground water between footings (JGJ 476)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..loads._gb_live_sources import gb55001
from ._codes import aci318
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._concrete import gb50010
from ._gb import jgj476, positive
from ._raft_slab import BARS, GRADE, PLACE, bars, least_bars, strip_moments

CALC_ID = "mechanical/C-5404"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError("invalid_value", f"{CALC_ID}: effective_depth must be below height.", hint="Both are in mm.")
    lift = 10.0 * v["water_head"]
    net = v["water_factor"] * lift - v["weight_factor"] * v["dead_load"]
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slab and its fill are heavier than the water pressure, so the slab does not bend upwards.",
            hint="Check dead_load and water_head. The slab then only needs its smallest steel.",
        )
    moments = strip_moments(net, v, CALC_ID)
    least = least_bars(v)
    names = ("column_support", "column_span", "middle_support", "middle_span", "edge")
    needed = {
        f"{n}_steel": max(bars(v, moments[f"{n}_moment"], CALC_ID), least) for n in names if f"{n}_moment" in moments
    }
    if all(x <= least for x in needed.values()):
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides everywhere, not the moments.")
    if v["height"] < 350.0:
        ctx.warn("slab_too_thin", "JGJ 476 asks for a thickness of at least 350 mm (7.2.3).")
    return {
        "net_uplift": net,
        "water_pressure": lift,
        "weight_ratio": v["dead_load"] / lift,
        **moments,
        **needed,
        "minimum_steel": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slab against ground water between footings (JGJ 476)",
        version="1.0.0",
        summary="Net uplift on a thin basement slab between separate footings, its moments in column strips and middle strips, and the bars at the top and at the bottom, to JGJ 476-2019, 7.2, and GB/T 50010, with the shares of ACI 318-95.",
        keywords=(
            "uplift slab",
            "hydrostatic slab",
            "waterproof slab",
            "slab between footings",
            "ground water pressure",
            "buoyancy",
            "抗浮板",
            "防水板",
            "地下室底板",
            "水浮力",
            "柱下板带",
            "独立基础",
            "JGJ 476",
        ),
        inputs=(
            positive("water_head", "Height of the design water level above the underside of the slab.", "m", "h_w"),
            positive(
                "dead_load",
                "Weight of the slab with the fill and floor on it, per area. Leave live loads out.",
                "kPa",
                "g",
            ),
            *PLACE,
            positive(
                "span", "Span in the direction of the moments, from centre to centre of the footings.", "m", "l_1"
            ),
            positive("cross_span", "Span across it; the mean of both sides if they differ.", "m", "l_2"),
            positive(
                "support_size",
                "Side of the footing along the span. The slab bends between the faces of the footings.",
                "m",
                "c_1",
            ),
            positive("height", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Effective depth of the slab.", "mm", "h_0"),
            GRADE,
            BARS,
            Param(
                "water_factor",
                "Partial factor of the water pressure.",
                unit="1",
                symbol="γ_W",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.5,
                default_reason="least factor of GB 55001-2021 for variable loads; the safe choice for water",
            ),
            Param(
                "weight_factor",
                "Partial factor of the weight, which helps.",
                unit="1",
                symbol="γ_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="largest factor of GB 55001-2021 for a permanent load that helps",
            ),
        ),
        outputs=(
            Output("net_uplift", "Design pressure that bends the slab upwards.", "kPa", "q_n"),
            Output("water_pressure", "Characteristic water pressure below the slab.", "kPa", "p_w"),
            Output("weight_ratio", "Weight of slab and fill over the water pressure.", "1", "g/p_w"),
            Output(
                "column_support_moment", "Column strip at the inner support: tension at the bottom.", "kN*m/m", "M_cs"
            ),
            Output("column_span_moment", "Column strip in the span: tension at the top.", "kN*m/m", "M_cm"),
            Output("middle_support_moment", "Middle strip at the inner support.", "kN*m/m", "M_ms"),
            Output("middle_span_moment", "Middle strip in the span.", "kN*m/m", "M_mm"),
            Output("edge_moment", "Column strip at the outer support of an end span.", "kN*m/m", "M_e"),
            Output("static_moment", "Whole moment of the panel, support and span together.", "kN*m", "M_0"),
            Output("clear_span", "Clear span, at least 0.65 of the span.", "m", "l_n"),
            Output("column_strip_width", "Width of the column strip.", "m", "b_cs"),
            Output("middle_strip_width", "Width of the middle strip.", "m", "b_ms"),
            Output("column_support_steel", "Bottom bars of the column strip at the footing.", "mm**2/m", "A_cs"),
            Output("column_span_steel", "Top bars of the column strip in the span.", "mm**2/m", "A_cm"),
            Output(
                "middle_support_steel", "Bottom bars of the middle strip in line with the footings.", "mm**2/m", "A_ms"
            ),
            Output("middle_span_steel", "Top bars of the middle strip in the span.", "mm**2/m", "A_mm"),
            Output("edge_steel", "Bottom bars of the column strip at the outer support.", "mm**2/m", "A_e"),
            Output("minimum_steel", "Smallest steel of each face.", "mm**2/m", "A_min"),
        ),
        formulas=(
            "q_n = γ_W·p_w − γ_G·g, p_w = γ_w·h_w, γ_w = 10 kN/m³",
            "l_n = max(l_1 − c_1, 0.65·l_1)",
            "M_0 = q_n·l_2·l_n²/8",
            "b_cs = min(l_1, l_2)/2, b_ms = l_2 − b_cs",
            "M_cs = 0.75·k_s·M_0/b_cs, M_ms = 0.25·k_s·M_0/b_ms",
            "M_cm = 0.60·k_m·M_0/b_cs, M_mm = 0.40·k_m·M_0/b_ms",
            "M_e = k_e·M_0/b_cs",
            "interior: k_s = 0.65, k_m = 0.35",
            "simply_supported: 0.75, 0.63, k_e = 0; slab_edge: 0.70, 0.52, 0.26",
            "edge_beam: 0.70, 0.50, k_e = 0.30; clamped: 0.65, 0.35, 0.65",
            "A = α_1·f_c·h_0·(1 − √(1 − 2·M/(α_1·f_c·h_0²)))/f_y",
            "A ≥ A_min = max(0.20 %, 0.45·f_t/f_y)·h",
            "h ≥ 350 mm",
        ),
        assumptions=(
            "The slab carries only the water. A soft layer below it keeps the settling footings from pressing it on the ground (7.2.5).",
            "The footings hold the slab like the columns of a flat slab, and the loads of the columns keep the footings down.",
            "At least three spans in each direction, with neighbouring spans that differ by no more than a third.",
        ),
        limitations=(
            SCOPE,
            "JGJ 476 asks for a two-way slab or a flat slab but gives no shares. The shares here are those of ACI 318-95.",
            "A slab that also shares the load of the building, or that hangs on anchors, needs another model.",
            "Punching beside the footings, crack width and the safety of the whole basement against floating need their own checks.",
            "The footings also feel the uplift: add its moments to theirs.",
        ),
        sources=(
            jgj476("7.2.3, 7.2.5", "How to calculate the slab, smallest thickness, and the soft layer below it."),
            aci318("13.2.1, 13.6.2 to 13.6.4", "Width of the strips, static moment and shares."),
            gb50010("6.2.10, 8.5.1", "Steel for bending and the smallest steel."),
            gb55001("3.1.13", "Partial factors."),
        ),
        related=(
            "mechanical/C-5107",
            "mechanical/C-5403",
            "mechanical/C-2412",
            "mechanical/C-4103",
        ),
        formula=_formula,
    )
)
