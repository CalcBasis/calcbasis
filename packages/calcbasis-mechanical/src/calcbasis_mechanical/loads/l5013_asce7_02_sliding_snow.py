"""mechanical/L-5013 — sliding snow on a lower roof, ASCE 7-02 7.9."""

from __future__ import annotations

from math import atan, degrees

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, SURFACES, asce7_02, warn_edition

CALC_ID = "mechanical/L-5013"

LIMITS = {"slippery": degrees(atan(0.25 / 12.0)), "other": degrees(atan(2.0 / 12.0))}
REACH = 15.0 * FT


def _formula(v, ctx):
    warn_edition(ctx)
    limit = LIMITS[v["surface"]]
    if v["slope"] <= limit:
        ctx.warn("not_required", "The upper roof is not steep enough for sliding snow (7.9).")
        return {"sliding_load": 0.0, "sliding_force": 0.0, "least_slope": limit}
    full = 0.4 * v["flat_roof_load"] * v["eave_to_ridge"]
    pressure = full / REACH
    out = {"sliding_load": pressure, "total_force": full, "least_slope": limit}
    width = v["lower_width"]
    if width is not None and width < REACH:
        ctx.warn("reduced", "The lower roof is narrower than 15 ft (4.6 m); the load was reduced in proportion.")
        out["sliding_force"], out["loaded_width"] = pressure * width, width
    else:
        out["sliding_force"], out["loaded_width"] = full, REACH
    if v["balanced_load"] is not None:
        out["combined_load"] = v["balanced_load"] + pressure
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sliding snow load on a lower roof (ASCE 7-02)",
        version="1.0.0",
        summary="Load of snow that slides from a sloped upper roof onto a lower roof to ASCE 7-02: 0.4 p_f W per length of eave, spread over 15 ft, on top of the balanced snow.",
        keywords=(
            "ASCE 7-02",
            "sliding snow",
            "snow sliding lower roof",
            "slippery roof",
            "canopy below roof",
            "美标雪荷载",
            "滑落雪",
            "高屋面滑雪",
            "低屋面",
        ),
        inputs=(
            Param(
                "flat_roof_load",
                "Flat roof snow load of the upper roof (mechanical/L-5002).",
                unit="kN/m^2",
                symbol="p_f",
                hard_min=0.0,
            ),
            Param(
                "eave_to_ridge",
                "Horizontal distance from eave to ridge of the upper roof.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("slope", "Slope of the upper roof.", unit="deg", symbol="θ", hard_min=0.0, hard_max=90.0),
            Param(
                "surface",
                "Surface of the upper roof: slippery (metal, slate, glass, smooth membrane) or other.",
                kind="choice",
                choices=SURFACES,
            ),
            Param(
                "lower_width",
                "Width of the lower roof from the upper eave.",
                unit="m",
                symbol="b_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "balanced_load",
                "Balanced snow load on the lower roof, to add.",
                unit="kN/m^2",
                symbol="p_b",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("sliding_load", "Uniform sliding snow load on the lower roof.", "kN/m^2", "p_sl"),
            Output("sliding_force", "Sliding load on the lower roof per length of eave.", "kN/m", "P_sl"),
            Output("combined_load", "Balanced plus sliding load.", "kN/m^2", "p_tot"),
            Output(
                "total_force", "Sliding load per length of eave before the reduction for a narrow roof.", "kN/m", "P_0"
            ),
            Output("loaded_width", "Width over which the load acts.", "m", "b_s"),
            Output("least_slope", "Slope above which sliding is considered.", "deg", "θ_min"),
        ),
        formulas=(
            "slippery: θ > 1/4 on 12 (1.19°); other: θ > 2 on 12 (9.46°)",
            "P_0 = 0.4 p_f W",
            "p_sl = P_0/15 ft, over 15 ft from the upper eave",
            "narrower lower roof: P_sl = P_0 b_l/15 ft",
            "p_tot = p_b + p_sl",
        ),
        assumptions=("The sliding load adds to the balanced load of the lower roof.",),
        limitations=(
            "A smaller load is allowed only where snow on the upper roof is blocked from sliding, or part of it slides clear of the lower roof.",
            "Impact of the falling snow is not covered.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("7.9", "Slope limits, total sliding load and its spread over the lower roof."),),
        related=(
            "mechanical/L-5002",
            "mechanical/L-5010",
        ),
        formula=_formula,
    )
)
