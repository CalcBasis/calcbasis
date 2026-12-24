"""mechanical/R-6302 — Tension across a strut that spreads (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-6302"


def _formula(v, ctx):
    load, near, wide, long = v["force"], v["loaded_width"], v["available_width"], v["height"]
    if wide < near:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: available_width must be at least loaded_width.",
            hint="It is the width of the wall or beam that the strut can use.",
        )
    half = long / 2.0
    partial = wide <= half
    if partial:
        spread = wide
        tension = (wide - near) / (4.0 * wide) * load
    else:
        if near > half:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the load is wider than half the length of the strut.",
                hint="Such a strut hardly spreads. Treat it as a strut of constant width.",
            )
        spread = min(0.5 * long + 0.65 * near, wide)
        tension = 0.25 * (1.0 - 0.7 * near / half) * load
    result = {"tension": tension, "tension_share": 100.0 * tension / load, "spread_width": spread}
    if v["yield_strength"] is not None:
        check_range("en1992", 30.0, v["yield_strength"], CALC_ID)
        result["steel"] = tension * 1e3 / (v["yield_strength"] / 1.15)
    if v["thickness"] is not None:
        result["end_stress"] = load * 1e3 / (near * v["thickness"])
        result["middle_stress"] = load * 1e3 / (spread * v["thickness"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tension across a strut that spreads (EN 1992-1-1)",
        version="1.0.0",
        summary="Tension across a concrete strut that widens between two loaded areas, and the steel for it, to EN 1992-1-1, 6.5.3 (3).",
        keywords=(
            "bottle strut",
            "bursting force",
            "transverse tension",
            "splitting",
            "partial discontinuity",
            "full discontinuity",
            "EN 1992",
            "Eurocode 2",
            "压杆横向拉力",
            "劈裂力",
            "局部受压分叉",
        ),
        inputs=(
            positive("force", "Compression in the strut.", "kN", "F"),
            positive("loaded_width", "Width of the loaded area at the end.", "mm", "a"),
            positive("available_width", "Width that the strut can use halfway between its ends.", "mm", "b"),
            positive("height", "Distance between the two loaded areas.", "mm", "H"),
            positive("thickness", "Thickness of the member. Only for the stresses.", "mm", "t", False),
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars across the strut.",
                unit="MPa",
                symbol="f_yk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tension", "Tension across the strut at each end.", "kN", "T"),
            Output("steel", "Steel for this tension at each end.", "mm**2", "A_s"),
            Output("tension_share", "Tension over the force of the strut.", "percent", "τ"),
            Output("spread_width", "Width of the strut halfway.", "mm", "b_ef"),
            Output("end_stress", "Stress at the loaded area.", "MPa", "σ_a"),
            Output("middle_stress", "Mean stress halfway.", "MPa", "σ_m"),
        ),
        formulas=(
            "b ≤ H/2: T = (b − a)/(4·b)·F, b_ef = b",
            "b > H/2: T = (1 − 0.7·a/h)·F/4, h = H/2, b_ef = 0.5·H + 0.65·a, not above b",
            "A_s = T/f_yd, f_yd = f_yk/1.15",
            "τ = T/F",
            "σ_a = F/(a·t), σ_m = F/(b_ef·t)",
        ),
        assumptions=(
            "The same load presses on both ends, in the middle of the width.",
            "The stresses spread first and then come together again. The steel crosses the strut where they turn.",
        ),
        limitations=(
            SCOPE_EN,
            "The steel is needed near both ends. Spread it over the length where the strut widens.",
            "For the stress in the strut and under the load see mechanical/R-6301.",
            "The two formulas do not meet at b = H/2. The code gives them so.",
        ),
        sources=(en1992("6.5.3 (3)", "Transverse tension in partial and full discontinuity regions."),),
        related=(
            "mechanical/R-6301",
            "mechanical/R-6202",
        ),
        formula=_formula,
    )
)
