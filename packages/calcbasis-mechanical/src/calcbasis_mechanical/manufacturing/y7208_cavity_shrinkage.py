"""mechanical/Y-7208 — cavity size with plastic shrinkage and its spread."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SHRINKAGE, scope_error

CALC_ID = "mechanical/Y-7208"


def _formula(v, ctx):
    low, high = v["smallest_shrinkage"] / 100.0, v["largest_shrinkage"] / 100.0
    if low > high:
        raise scope_error(CALC_ID, "the smallest shrinkage is above the largest.", "Exchange the two values.")
    middle = 0.5 * (low + high)
    cavity = v["part_size"] / (1.0 - middle)
    half = 0.5 * v["mold_tolerance"]
    if half >= cavity:
        raise scope_error(CALC_ID, "the mould tolerance is larger than the part.", "Check the sizes.")
    small, large = (cavity - half) * (1.0 - high), (cavity + half) * (1.0 - low)
    use = (large - small) / v["part_tolerance"]
    if use > 1.0:
        ctx.warn("tolerance_exceeded", "Shrinkage and mould alone use up more than the tolerance of the part.")
    left = v["part_tolerance"] - v["mold_tolerance"] * (1.0 - middle)
    return {
        "cavity_size": cavity,
        "smallest_part": small,
        "largest_part": large,
        "spread": large - small,
        "tolerance_use": use,
        "allowed_range": max(0.0, 100.0 * left / cavity),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cavity size with plastic shrinkage and its spread",
        version="1.0.0",
        summary="Cavity or core size for a plastic part from the range of the shrinkage, the smallest and largest part to expect and the share of the tolerance that shrinkage and mould making use up.",
        keywords=(
            "mould shrinkage",
            "cavity size",
            "part tolerance",
            "plastic shrinkage",
            "收缩率",
            "型腔尺寸",
            "塑料件公差",
            "模具尺寸",
        ),
        inputs=(
            Param(
                "part_size",
                "Middle of the tolerance zone of the part.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "smallest_shrinkage", "Smallest shrinkage.", unit="percent", symbol="s_1", hard_min=0.0, hard_max=20.0
            ),
            Param("largest_shrinkage", "Largest shrinkage.", unit="percent", symbol="s_2", hard_min=0.0, hard_max=20.0),
            Param(
                "part_tolerance",
                "Width of the tolerance zone of the part.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mold_tolerance",
                "Width of the tolerance zone of the mould.",
                unit="mm",
                symbol="T_m",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("cavity_size", "Size of the cavity or the core, middle of its zone.", "mm", "L_m"),
            Output("smallest_part", "Smallest part.", "mm", "L_1"),
            Output("largest_part", "Largest part.", "mm", "L_2"),
            Output("spread", "Largest less smallest part.", "mm", "ΔL"),
            Output("tolerance_use", "Spread over tolerance of the part.", "1", "u"),
            Output("allowed_range", "Range of the shrinkage that the tolerance allows, in points.", "percent", "Δs"),
        ),
        formulas=(
            "s_m = (s_1 + s_2)/2, L_m = L/(1 − s_m)",
            "L_1 = (L_m − T_m/2)·(1 − s_2), L_2 = (L_m + T_m/2)·(1 − s_1)",
            "ΔL = L_2 − L_1 = L_m·(s_2 − s_1) + T_m·(1 − s_m)",
        ),
        assumptions=(
            "The shrinkage is counted from the size of the cold mould, as in the data sheets of plastics.",
            "Worst case: all deviations point the same way.",
        ),
        limitations=(
            "Along and across the flow the shrinkage can differ, above all with fibres; run the calculation for both directions.",
            "Wear of the cavity, flash and warping are not counted.",
            "Shrinkage goes on for days in crystalline plastics.",
        ),
        sources=(SHRINKAGE,),
        related=(
            "mechanical/Y-7011",
            "mechanical/Y-7209",
            "mechanical/Y-7202",
        ),
        formula=_formula,
    )
)
