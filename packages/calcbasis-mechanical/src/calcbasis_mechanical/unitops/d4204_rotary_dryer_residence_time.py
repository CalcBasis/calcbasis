"""mechanical/D-4204 — time of the material in a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROTARY_DRYER, one_of, positive, scope_error

CALC_ID = "mechanical/D-4204"


def _formula(v, ctx):
    length, d = v["length"], v["diameter"]
    if one_of(CALC_ID, v, ("solid_flux", "dry_solid_flow")) == "solid_flux":
        flux = v["solid_flux"]
    else:
        flux = v["dry_solid_flow"] / (math.pi / 4.0 * d**2)
    still = 0.23 * length / (v["slope"] * v["speed"] ** 0.9 * d)
    size = 5.0 / math.sqrt(v["particle_size"])
    drift = 1.97 * size * length * v["gas_mass_velocity"] / flux
    counter = v["flow_direction"] == "counter"
    time = still + drift if counter else still - drift
    if time <= 0.0:
        raise scope_error(
            CALC_ID,
            "the gas would blow the material through the shell faster than it falls.",
            "Take less gas, coarser material or a larger shell.",
        )
    if drift > still:
        ctx.warn("strong_drift", "The gas moves the material more than the slope does; the relation is unsure here.")
    if not 5.0 <= time <= 120.0:
        ctx.warn("unusual_time", "The material usually stays between 5 minutes and 2 hours in a rotary dryer.")
    return {
        "residence_time": time,
        "time_without_gas": still,
        "gas_effect": drift if counter else -drift,
        "solid_velocity": length / time,
        "solid_flux_used": flux,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer: residence time of the material",
        version="1.0.0",
        summary=(
            "Mean time that the material needs through a rotary dryer from the slope, the speed and the drift by "
            "the gas (Friedman and Marshall)."
        ),
        keywords=(
            "retention time rotary dryer",
            "Friedman Marshall",
            "residence time rotary drum",
            "slope of rotary dryer",
            "停留时间",
            "转筒干燥器停留时间",
            "物料通过时间",
            "筒体斜度",
            "回转窑停留时间",
        ),
        inputs=(
            positive("length", "Length of the shell.", "m", "L"),
            positive("diameter", "Inside diameter of the shell.", "m", "D"),
            positive("slope", "Slope of the shell, height over length.", "1", "S", hard_max=0.2),
            positive("speed", "Speed of the shell.", "rpm", "N"),
            positive("particle_size", "Mean particle size by weight.", "um", "d_p"),
            positive(
                "gas_mass_velocity", "Mass velocity of the gas over the empty cross section.", "kg/(m**2*hour)", "G_c"
            ),
            positive(
                "solid_flux",
                "Dry solid per cross section. Give this or the flow.",
                "kg/(m**2*hour)",
                "F",
                required=False,
            ),
            positive("dry_solid_flow", "Flow of dry solid.", "kg/h", "L_s", required=False),
            Param(
                "flow_direction",
                "counter when gas and material move against each other, parallel when they move together.",
                kind="choice",
                choices=("counter", "parallel"),
                required=False,
                default="counter",
                default_reason="most common",
            ),
        ),
        outputs=(
            Output("residence_time", "Mean time in the shell.", "min", "θ"),
            Output("time_without_gas", "Time from slope and speed alone.", "min", "θ_0"),
            Output("gas_effect", "Time that the gas adds, or takes away in parallel flow.", "min", "Δθ"),
            Output("solid_velocity", "Mean speed of the material along the shell.", "m/min", "u_s"),
            Output("solid_flux_used", "Dry solid per cross section.", "kg/(m**2*hour)", "F_1"),
        ),
        formulas=(
            "θ_0 = 0.23·L/(S·N^0.9·D)",
            "Δθ = 1.97·B·L·G_c/F_1, with B = 5·d_p^(−1/2) and d_p in µm; negative in parallel flow",
            "θ = θ_0 + Δθ, u_s = L/θ",
            "F_1 = F or L_s/[(π/4)·D²]",
        ),
        assumptions=(("The shell has flights and is filled normally, to about 5 to 15 % of its volume."),),
        limitations=(
            ("Sticky material, dams and special flights change the time; a test with a tracer gives it surely."),
            ("It is a mean: fine and coarse particles need different times."),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4205",
            "mechanical/D-4206",
            "mechanical/D-4203",
            "mechanical/D-4004",
        ),
        formula=_formula,
    )
)
