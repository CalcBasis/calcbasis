"""mechanical/L-1211 — roof dust load adjustments, GB 50009-2012 5.4.1 notes, 5.4.2 and 5.4.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import gb50009

CALC_ID = "mechanical/L-1211"
HEAP = {"none": 1.0, "high_low_step": 2.0, "gutter": 1.4}


def slope_factor(angle: float) -> float:
    if angle <= 25.0:
        return 1.0
    if angle >= 45.0:
        return 0.0
    return (45.0 - angle) / 20.0


def _formula(v, ctx):
    ks = slope_factor(v["roof_slope"])
    kh = HEAP[v["heap_location"]]
    q = v["dust_load"] * ks * kh
    out = {"design_dust_load": q, "slope_factor": ks, "heap_factor": kh}
    if v["heap_location"] == "high_low_step":
        if v["height_step"] is None:
            ctx.warn("heap_width", "The 2.0 factor applies within twice the roof height step, not more than 6 m.")
        else:
            out["heap_width"] = min(2.0 * v["height_step"], 6.0)
    elif v["heap_location"] == "gutter":
        out["heap_width"] = 3.0
    if kh > 1.0:
        ctx.warn("roof_members_only", "The heap factor is for roof slabs and purlins (5.4.2).")
    snow, roof = v["snow_load"], v["roof_live_load"]
    if snow is not None or roof is not None:
        other = max(snow or 0.0, roof or 0.0)
        out["concurrent_load"] = other
        out["total_with_concurrent"] = q + other
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof dust load: slope, heaps and combination (GB 50009)",
        version="1.0.0",
        summary=(
            "Design roof dust load from the characteristic value of Table 5.4.1: interpolated to zero between "
            "25° and 45° roof slope, times 2.0 at high-low roof steps or 1.4 at gutters for slabs and purlins, "
            "and added to the larger of snow and inaccessible-roof live load (GB 50009-2012 5.4)."
        ),
        keywords=("GB 50009", "dust load", "ash load", "屋面积灰荷载", "积灰", "灰堆增大系数", "活荷载"),
        inputs=(
            Param(
                "dust_load",
                "Characteristic dust load from Table 5.4.1-1 or 5.4.1-2.",
                unit="kN/m^2",
                symbol="q_a",
                hard_min=0.0,
            ),  # fmt: skip
            Param("roof_slope", "Roof slope angle.", unit="deg", symbol="α", hard_min=0.0, hard_max=90.0),
            Param(
                "heap_location",
                "none, high_low_step (within 2Δh ≤ 6 m) or gutter (within 3 m).",
                kind="choice",
                choices=tuple(HEAP),
                default="none",
                default_reason="General roof area.",
            ),  # fmt: skip
            Param(
                "height_step",
                "Height difference at a high-low roof step.",
                unit="m",
                symbol="Δh",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param("snow_load", "Roof snow load.", unit="kN/m^2", symbol="s_k", required=False, hard_min=0.0),
            Param(
                "roof_live_load",
                "Inaccessible-roof live load.",
                unit="kN/m^2",
                symbol="q_r",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("design_dust_load", "Dust load after slope and heap factors.", "kN/m^2", "q_a,d"),
            Output(
                "total_with_concurrent",
                "Dust load plus the larger of snow and roof live load.",
                "kN/m^2",
                "q_a,d + max(s_k, q_r)",
            ),  # fmt: skip
            Output("heap_width", "Width over which the heap factor applies.", "m", "b_h"),
            Output("slope_factor", "Slope factor (1 to 25°, 0 from 45°).", "1", "k_α", intermediate=True),
            Output("heap_factor", "Heap factor.", "1", "k_h", intermediate=True),
            Output(
                "concurrent_load", "Larger of snow and roof live load.", "kN/m^2", "max(s_k, q_r)", intermediate=True
            ),  # fmt: skip
        ),
        formulas=(
            "q_a,d = k_α k_h q_a, k_α = 1 (α ≤ 25°), (45 − α)/20, 0 (α ≥ 45°)",
            "k_h = 2.0 (2Δh ≤ 6 m at steps), 1.4 (3 m at gutters); with max(s_k, q_r)",
        ),
        assumptions=("Linear interpolation between 25° and 45° as note 1 of Table 5.4.1-1 allows.",),
        limitations=(
            "The characteristic dust loads of Tables 5.4.1-1 and 5.4.1-2 are the user's input.",
            "Cleaning equipment loads are separate (note 2).",
        ),
        sources=(
            gb50009(
                "5.4.1 notes 1 and 2, 5.4.2, 5.4.3",
                "Dust loads apply for slopes up to 25°, none above 45°, interpolate between; heap factors for "
                "roof slabs and purlins 2.0 within twice the height step but not over 6.0 m at high-low "
                "roofs, 1.4 within 3.0 m at gutters; combine with the larger of snow and inaccessible-roof "
                "live load.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1209", "mechanical/L-5202"),
        formula=_formula,
    )
)
