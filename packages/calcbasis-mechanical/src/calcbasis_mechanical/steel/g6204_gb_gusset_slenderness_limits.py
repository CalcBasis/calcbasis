"""mechanical/G-6204 — GB 50017 slenderness and geometry limits of truss gusset plates."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6204"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.2.3; 12.2.4",
    note="Truss gusset plates under a compression diagonal. With a vertical web member attached: no "
    "stability calculation when c/t ≤ 15·ε_k, otherwise Annex G, and c/t never above 22·ε_k. Without a "
    "vertical: capacity 0.8·b_e·t·f when c/t ≤ 10·ε_k, otherwise Annex G, and c/t never above 17.5·ε_k. "
    "c is the clear distance along the diagonal axis from the middle of the end of its connected leg to "
    "the chord. The free edge length l_f is not more than 60·ε_k·t; the plate edge makes at least 15° "
    "with the axis of a web member; the diagonal meets the chord at 30° to 60°. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# (limit below which Annex G is not needed, absolute limit), both times ε_k
LIMITS = {"with_vertical": (15.0, 22.0), "without_vertical": (10.0, 17.5)}
FREE_EDGE = 60.0
_TOL = 1.0 + 1e-9


def epsilon_k(yield_strength: float) -> float:
    return math.sqrt(235.0 / yield_strength)


def _formula(v, ctx):
    c, t = v["clear_distance"], v["thickness"]
    eps = epsilon_k(v["yield_strength"])
    simple, upper = (k * eps for k in LIMITS[v["gusset_type"]])
    out = {
        "epsilon": eps,
        "slenderness": c / t,
        "simple_limit": simple,
        "upper_limit": upper,
        "simple_thickness": c / simple,
        "minimum_thickness": c / upper,
        "free_edge_limit": FREE_EDGE * eps,
        "largest_free_edge": FREE_EDGE * eps * t,
    }
    if out["slenderness"] > upper * _TOL:
        ctx.warn("slenderness_limit_exceeded", "c/t is above the largest value allowed; thicken the plate.")
    elif out["slenderness"] > simple * _TOL:
        ctx.warn("annex_g_required", "c/t is above the simple limit: check stability by Annex G (G-6206).")
    if v["free_edge_length"] is not None:
        out["free_edge_slenderness"] = v["free_edge_length"] / t
        out["minimum_thickness"] = max(out["minimum_thickness"], v["free_edge_length"] / (FREE_EDGE * eps))
        if out["free_edge_slenderness"] > out["free_edge_limit"] * _TOL:
            ctx.warn("free_edge_too_long", "l_f/t is above 60·ε_k: thicken the plate or stiffen the free edge.")
    if v["edge_angle"] is not None and v["edge_angle"] < 15.0:
        ctx.warn("edge_angle_too_small", "The plate edge should make at least 15° with the web member axis.")
    if v["diagonal_angle"] is not None and not 30.0 <= v["diagonal_angle"] <= 60.0:
        ctx.warn("diagonal_angle_out_of_range", "The diagonal should meet the chord at 30° to 60°.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Truss gusset plate slenderness and free edge limits (GB 50017)",
        version="1.0.0",
        summary=(
            "Limits on a truss gusset plate under a compression diagonal per GB 50017 clauses 12.2.3 and "
            "12.2.4: c/t against the value below which no Annex G stability check is needed and against "
            "its largest value, the free edge length against 60·ε_k·t, the least thickness, and the angle rules."
        ),
        keywords=(
            "GB 50017 gusset plate free edge length limit",
            "truss gusset c/t slenderness limit",
            "gusset plate minimum thickness compression diagonal",
            "gusset free edge stiffening 60 epsilon",
            "节点板自由边长度限值",
            "节点板 c/t 限值",
            "桁架节点板 最小厚度",
            "节点板 自由边 加劲",
        ),
        inputs=(
            Param(
                "gusset_type",
                "Gusset with a vertical web member attached, or without one.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "clear_distance",
                "Clear distance along the diagonal from the middle of the end of its connected leg to the chord.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param("thickness", "Gusset plate thickness.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the gusset steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "free_edge_length",
                "Length of the free edge of the gusset.",
                unit="mm",
                symbol="l_f",
                required=False,
                **_POS,
            ),
            Param(
                "edge_angle",
                "Angle between the plate edge and the axis of the web member.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "diagonal_angle",
                "Angle between the diagonal and the chord.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("slenderness", "c/t.", "1", "c/t"),
            Output("simple_limit", "c/t up to which Annex G is not needed.", "1", "k_1·ε_k"),
            Output("upper_limit", "Largest c/t allowed.", "1", "k_2·ε_k"),
            Output("minimum_thickness", "Least thickness for the c/t and free edge limits.", "mm", "t_min"),
            Output("simple_thickness", "Thickness at which Annex G is no longer needed.", "mm", "t_1"),
            Output("free_edge_slenderness", "l_f/t.", "1", "l_f/t"),
            Output("free_edge_limit", "60·ε_k.", "1", "60·ε_k"),
            Output("largest_free_edge", "Longest free edge for the thickness entered.", "mm", "l_f,max"),
            Output("epsilon", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y)",
            "with a vertical: c/t ≤ 15·ε_k no stability check; c/t ≤ 22·ε_k always",
            "without a vertical: c/t ≤ 10·ε_k simple capacity; c/t ≤ 17.5·ε_k always",
            "l_f/t ≤ 60·ε_k",
        ),
        assumptions=("The diagonal is in compression; a gusset under a tension diagonal has no c/t limit here.",),
        limitations=(
            "Limits only. Strength is checked by clauses 12.2.1 and 12.2.2 (G-6205) and stability by Annex G (G-6206).",
            "A free edge longer than 60·ε_k·t needs an edge stiffener; its design is not covered.",
            "The limits of other codes for gusset free edges are not included.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6205", "mechanical/G-6206"),
        formula=_formula,
    )
)
