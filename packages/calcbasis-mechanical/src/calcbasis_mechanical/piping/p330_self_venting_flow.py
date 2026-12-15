"""mechanical/P-330 — self-venting gravity flow in vertical and side-outlet lines (Froude number criterion)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import FLOW

CALC_ID = "mechanical/P-330"
G = 9.80665
FR_LIMIT = 0.3

SIMPSON = Source(
    title="Self-venting flow criterion, Froude number below 0.3 (Simpson, 1968)",
    license_status="method_cited",
    note="Liquid entering a vertical or downward-sloping line from a vessel runs without drawing gas down, "
    "and lets gas return upward, when Fr = v/√(g·d) based on the full pipe area is below about 0.3; the line "
    "then runs less than half full at the entrance. L. L. Simpson, Chemical Engineering, 17 June 1968, as "
    "cited in Perry's Chemical Engineers' Handbook (8th ed., p. 6-29). The limit of 0.3 was confirmed from a "
    "published article citing Perry; neither Simpson's paper nor Perry was consulted.",
    url="https://www.chemicalprocessing.com/processing-equipment/fluid-handling/article/11373640/insites-assess-the-gravity-of-the-situation-chemical-processing",
)


def _formula(v, ctx):
    q = v["volumetric_flow"] / 3600.0
    limit = v["froude_limit"]
    # d for which Fr = limit at this flow: Q = limit·√(g·d)·(π/4)·d²
    d_min = (4.0 * q / (math.pi * limit * math.sqrt(G))) ** 0.4
    out = {"minimum_diameter": d_min * 1e3}
    if v["inside_diameter"] is not None:
        d = v["inside_diameter"] * 1e-3
        area = math.pi / 4.0 * d**2
        velocity = q / area
        froude = velocity / math.sqrt(G * d)
        out.update(
            froude_number=froude,
            velocity=velocity,
            maximum_self_venting_flow=limit * math.sqrt(G * d) * area * 3600.0,
        )
        if froude >= limit:
            ctx.warn(
                "not_self_venting",
                f"Fr = {froude:.2f} is not below {limit:g}: the line will draw gas down with the liquid and may "
                "surge, gulp or siphon. Enlarge it to the minimum diameter shown, or design it to run full "
                "(sealed inlet with enough submergence, vent or vacuum breaker as needed).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Self-venting gravity flow line",
        version="1.0.0",
        summary=(
            "Checks or sizes a gravity drain, overflow or side-draw line so that it is self-venting: the Froude "
            "number Fr = v/√(g·d), with v on the full pipe area, must stay below about 0.3. Gives the Froude "
            "number of a line, the largest self-venting flow it can carry, and the smallest diameter for a "
            "given flow, d = (4·Q/(π·Fr·√g))^0.4."
        ),
        keywords=(
            "self-venting line",
            "gravity flow Froude number",
            "overflow line sizing",
            "vertical downflow drain sizing",
            "side draw line sizing",
            "自排气管线",
            "重力流管径",
            "溢流管",
        ),
        inputs=(
            FLOW,
            Param(
                "inside_diameter",
                "Inside diameter of the line to check. Leave out to get only the minimum diameter.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "froude_limit",
                "Froude number below which the line is taken as self-venting.",
                symbol="Fr_max",
                default=FR_LIMIT,
                default_reason="Simpson's criterion as cited in Perry's handbook; some company standards use 0.25 "
                "for margin",
                hard_min=0.05,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("minimum_diameter", "Smallest inside diameter that is self-venting at this flow.", "mm", "d_min"),
            Output("froude_number", "Froude number of the given line.", "1", "Fr"),
            Output("maximum_self_venting_flow", "Largest self-venting flow of the given line.", "m**3/h", "Q_max"),
            Output("velocity", "Velocity on the full pipe area.", "m/s", "v", intermediate=True),
        ),
        formulas=(
            "Fr = v/√(g·d), v = 4·Q/(π·d²)",
            "Fr < Fr_max",
            "d_min = (4·Q/(π·Fr_max·√g))^0.4",
            "Q_max = Fr_max·√(g·d)·(π/4)·d²",
        ),
        assumptions=(
            "Liquid enters the line by gravity from a vessel, tray or channel with gas above it.",
            "Gas density is negligible beside the liquid density.",
        ),
        limitations=(
            "A sizing criterion from experiments on vessel outlets; it says nothing about the pressure drop "
            "or capacity of the line further down (mechanical/P-308 for sloping lines running partly full).",
            "Foaming or flashing liquids and lines with pockets need more margin.",
            "Lines meant to run full, such as siphons and barometric legs, are designed differently.",
        ),
        sources=(SIMPSON,),
        related=("mechanical/P-308", "mechanical/P-302", "mechanical/P-335"),
        formula=_formula,
    )
)
