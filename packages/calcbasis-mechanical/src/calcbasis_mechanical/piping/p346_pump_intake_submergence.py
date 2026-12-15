"""mechanical/P-346 — minimum submergence of a pump intake against surface vortices."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-346"
G = 9.80665

HI_98 = Source(
    title="ANSI/HI 9.8, Rotodynamic pumps for pump intake design: minimum submergence (after Hecker, 1987)",
    license_status="method_cited",
    note="S = D·(1 + 2.3·F_D) with F_D = V/√(g·D), V being the flow divided by the area of the diameter D, and "
    "S measured from the free surface to the plane of the inlet (to the centre of entry for a side inlet). "
    "The standard was not read; the two equations and the definitions of D, V and S were checked against "
    "the Hydraulic Institute's own online summary (datatool.pumps.org, pump fundamentals, submergence). The "
    "inlet velocity ranges the standard recommends are not reproduced here.",
)


def _formula(v, ctx):
    d = v["inlet_diameter"] * 1e-3
    velocity = v["volumetric_flow"] / 3600.0 / (math.pi / 4.0 * d**2)
    froude = velocity / math.sqrt(G * d)
    needed = d * (1.0 + 2.3 * froude)
    out = {"minimum_submergence": needed, "inlet_velocity": velocity, "froude_number": froude}
    actual = v["available_submergence"]
    if actual is not None:
        out["submergence_ratio"] = actual / needed
        if actual < needed:
            ctx.warn(
                "submergence_below_minimum",
                f"The available submergence of {actual:.3g} m is below the {needed:.3g} m needed; expect "
                "air-drawing surface vortices. Raise the minimum level, enlarge the bell or lower the flow.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump intake minimum submergence",
        version="1.0.0",
        summary=(
            "Minimum liquid depth above a pump suction bell or pipe inlet that keeps strong air-drawing "
            "surface vortices away, from the inlet Froude number by the ANSI/HI 9.8 relation, with a check "
            "of the available submergence."
        ),
        keywords=(
            "minimum submergence",
            "pump intake vortex",
            "suction bell submergence",
            "ANSI/HI 9.8",
            "Froude number intake",
            "sump low level",
            "泵吸入口淹没深度",
            "最小淹没深度",
            "吸水喇叭口",
            "旋涡吸气",
        ),
        inputs=(
            Param(
                "volumetric_flow",
                "Highest flow through this inlet.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_diameter",
                "Outside diameter of the suction bell, or inside diameter of a plain pipe inlet.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "available_submergence",
                "Depth of the lowest operating liquid level above the inlet. Optional: when given it is "
                "compared with the minimum.",
                unit="m",
                symbol="S_a",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("minimum_submergence", "Minimum depth of liquid above the inlet.", "m", "S"),
            Output("submergence_ratio", "Available submergence divided by the minimum.", "", "S_a/S"),
            Output("inlet_velocity", "Velocity through the area of the inlet diameter.", "m/s", "V"),
            Output("froude_number", "Froude number of the inlet.", "", "F_D"),
        ),
        formulas=(
            "V = 4·Q/(π·D²)",
            "F_D = V/√(g·D)",
            "S = D·(1 + 2.3·F_D)",
        ),
        assumptions=(
            "Clear liquid with a free surface and an approach flow that is reasonably uniform, as the "
            "standard's intake geometries provide.",
            "The submergence is measured to the inlet plane of a bell facing down, or to the centre of a side "
            "or upward-facing inlet.",
        ),
        limitations=(
            "This guards against surface vortices only. The level must also satisfy the pump's NPSH required "
            "(mechanical/P-337); the higher of the two governs.",
            "Poor approach flow, swirl or nearby walls can cause vortices at greater depth; the standard's "
            "sump dimensions or a model test deal with those.",
            "Vortex suppressors and other devices that allow less submergence are not covered.",
        ),
        sources=(HI_98,),
        related=("mechanical/P-337", "mechanical/P-344", "mechanical/P-330"),
        formula=_formula,
    )
)
