"""mechanical/V-9101 — tube-side velocity and number of tube passes of a tubular exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9101"

CONTINUITY = Source(
    title="Continuity equation for the tube side of a multi-pass exchanger; velocity guidance of the heat "
    "exchanger design texts (Kern, Process Heat Transfer; Coulson and Richardson's Chemical Engineering, "
    "volume 6, chapter 12)",
    license_status="public_domain",
    note="v = ṁ/(ρ·a_p) with the flow area of one pass a_p = (N_t/N_p)·π·d_i²/4. The commonly quoted "
    "tube-side liquid velocities are about 1 to 2.5 m/s, up to about 4 m/s to reduce fouling, and not much "
    "below 1 m/s; they are rules of experience that differ between sources and tube materials, restated from "
    "general knowledge; the books were not read for this entry.",
)


def _formula(v, ctx):
    d_o, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall thickness of {wall:g} mm leaves no bore in a tube of {d_o:g} mm.",
            hint="tube_wall_thickness is one wall, not twice the wall.",
        )
    tubes, passes = v["tube_count"], v["tube_passes"]
    if passes > tubes:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {passes:g} passes need at least as many tubes; {tubes:g} were given.",
            hint="tube_count is the total number of tubes in the bundle.",
        )
    per_pass = tubes / passes
    bore = math.pi * (d_i / 1e3) ** 2 / 4.0
    area = per_pass * bore
    flux = v["mass_flow"] / area
    velocity = flux / v["density"]
    out = {
        "velocity": velocity,
        "mass_velocity": flux,
        "flow_area_per_pass": area * 1e6,
        "tubes_per_pass": per_pass,
        "inside_diameter": d_i,
    }
    if v["dynamic_viscosity"] is not None:
        out["reynolds_number"] = flux * (d_i / 1e3) / (v["dynamic_viscosity"] * 1e-3)
        if out["reynolds_number"] < 10000.0:
            ctx.warn(
                "not_fully_turbulent",
                f"Re = {out['reynolds_number']:.4g} is below 10 000: the tube-side flow is laminar or "
                "transitional and the film coefficient is low and uncertain. More passes raise the velocity.",
            )
    if v["target_velocity"] is not None:
        ideal = v["target_velocity"] / (velocity / passes)
        suggested = 1.0 if ideal < 1.5 else max(2.0, 2.0 * round(ideal / 2.0))
        out["passes_for_target"] = min(suggested, 16.0)
    if v["density"] > 400.0:
        if velocity < 0.9:
            ctx.warn(
                "low_velocity",
                f"A liquid velocity of {velocity:.3g} m/s is low: solids settle and fouling grows quickly "
                "below about 1 m/s. More tube passes raise it.",
            )
        elif velocity > 3.0:
            ctx.warn(
                "high_velocity",
                f"A liquid velocity of {velocity:.3g} m/s is high: check the pressure drop, and erosion for "
                "soft tube materials such as copper alloys. Fewer passes lower it.",
            )
    if abs(per_pass - round(per_pass)) > 1e-9:
        ctx.warn(
            "uneven_passes",
            f"{tubes:g} tubes do not divide evenly into {passes:g} passes; the result uses the mean of "
            f"{per_pass:.4g} tubes per pass.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube-side velocity and number of tube passes",
        version="1.0.0",
        summary=(
            "Velocity, mass velocity and Reynolds number in the tubes of a shell-and-tube exchanger from "
            "the flow, the tube size, the number of tubes and the number of tube passes; and the number of "
            "passes that brings the velocity closest to a target."
        ),
        keywords=(
            "tube side velocity",
            "tube passes",
            "number of passes",
            "mass velocity",
            "tube Reynolds number",
            "heat exchanger tube velocity",
            "管程流速",
            "管程数",
            "管内流速",
            "质量流速",
            "换热管流速",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Mass flow on the tube side.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the tube-side fluid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_outside_diameter",
                "Outside diameter of the tubes.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_wall_thickness",
                "Wall thickness of the tubes.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_count", "Total number of tubes in the bundle.", unit="1", symbol="N_t", whole=True, hard_min=1.0
            ),
            Param(
                "tube_passes",
                "Number of tube passes (1, 2, 4, 6 ...). No default.",
                unit="1",
                symbol="N_p",
                whole=True,
                hard_min=1.0,
                hard_max=16.0,
            ),
            Param(
                "dynamic_viscosity",
                "Dynamic viscosity of the tube-side fluid (optional; gives the Reynolds number).",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "target_velocity",
                "Velocity aimed at (optional; gives the number of passes that comes closest).",
                unit="m/s",
                symbol="v_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("velocity", "Mean velocity in the tubes.", "m/s", "v"),
            Output("mass_velocity", "Mass flow per unit flow area.", "kg/(m**2*s)", "G"),
            Output("reynolds_number", "Reynolds number in the tubes (with the viscosity).", "1", "Re"),
            Output(
                "passes_for_target",
                "Number of passes (1 or an even number) closest to the target velocity.",
                "1",
                "N_p,t",
            ),
            Output("flow_area_per_pass", "Flow area of one pass.", "mm**2", "a_p", intermediate=True),
            Output("tubes_per_pass", "Tubes in one pass.", "1", "n_p", intermediate=True),
            Output("inside_diameter", "Inside diameter of the tubes.", "mm", "d_i", intermediate=True),
        ),
        formulas=(
            "a_p = (N_t/N_p)·π·d_i²/4, d_i = d_o − 2·s",
            "G = ṁ/a_p, v = G/ρ",
            "Re = G·d_i/μ",
        ),
        assumptions=(
            "The flow divides equally over the tubes of a pass and the passes have equal numbers of tubes.",
            "Fluid properties at the mean tube-side temperature.",
        ),
        limitations=(
            "The velocity warnings are for liquids (density above 400 kg/m³); gases and vapours are sized by "
            "pressure drop, typically at 10 to 30 m/s near atmospheric pressure.",
            "More passes raise the pressure drop roughly with the cube of the number of passes and lower "
            "the LMTD correction factor only slightly; the pressure drop is not calculated here.",
        ),
        sources=(CONTINUITY,),
        related=("mechanical/V-9013", "mechanical/P-813", "mechanical/V-9008"),
        formula=_formula,
    )
)
