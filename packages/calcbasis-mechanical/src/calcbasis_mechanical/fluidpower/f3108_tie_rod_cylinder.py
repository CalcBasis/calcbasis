"""mechanical/F-3108 — tie rods of a cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE
from ._oil import positive

CALC_ID = "mechanical/F-3108"

TIE_RODS = Source(
    title="CalcBasis derivation: barrel clamped by tie rods under inner pressure",
    license_status="own_derivation",
    note="Springs side by side: the rods get longer by as much as the barrel does. The pressure also widens the barrel and "
    "so makes it shorter by Poisson's ratio, which takes 2·ν of the pressure force off the share of the rods.",
)


def _formula(v, ctx):
    bore, outer, count = v["bore_diameter"], v["barrel_outer_diameter"], v["rod_count"]
    if outer <= bore:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the barrel must be wider outside than its bore. No result is returned.",
            hint="Check that the two diameters were not swapped.",
        )
    force = v["pressure"] / 10.0 * math.pi / 4.0 * bore**2  # N
    area, preload = v["stress_area"], 1000.0 * v["preload"]
    rods = count * v["rod_modulus"] * area / v["rod_length"]
    barrel = v["barrel_modulus"] * math.pi / 4.0 * (outer**2 - bore**2) / v["barrel_length"]
    share = rods / (rods + barrel)
    felt = share * (1.0 - 2.0 * v["poisson_ratio"])
    clamp = count * preload - (1.0 - felt) * force
    lifted = clamp < 0.0
    extra = force / count - preload if lifted else felt * force / count
    if lifted:
        ctx.warn("head_lifts", "The preload is too small: the head lifts off the barrel and the seal can fail.")
    stress = (preload + extra) / area
    out = {
        "pressure_force": force / 1000.0,
        "rod_force": (preload + extra) / 1000.0,
        "rod_stress": stress,
        "stress_amplitude": extra / 2.0 / area,
        "residual_clamp": max(0.0, clamp) / 1000.0,
        "lift_off_pressure": count * preload / (1.0 - felt) / force * v["pressure"],
        "least_preload": (1.0 - felt) * force / count / 1000.0,
        "load_share": felt,
        "stiffness_ratio": share,
    }
    if v["yield_strength"] is not None:
        out["yield_safety"] = v["yield_strength"] / stress
        if out["yield_safety"] < 1.0:
            ctx.warn("rod_yields", "The stress in the tie rods is above their yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tie-rod cylinder: preload, rod stress and lift-off pressure",
        version="1.0.0",
        summary=(
            "Force and stress in the tie rods of a hydraulic cylinder at working pressure, the clamping force "
            "left between barrel and heads, the pressure at which a head lifts off, and the smallest preload that "
            "prevents it."
        ),
        keywords=(
            "tie rod cylinder",
            "tie rod preload",
            "tie rod stress",
            "head lifts off barrel",
            "cylinder tie bolts",
            "拉杆式液压缸",
            "拉杆预紧力",
            "拉杆应力",
            "缸盖抬起压力",
            "拉杆缸",
        ),
        inputs=(
            BORE,
            positive("barrel_outer_diameter", "Outer diameter of the barrel.", "mm", "D_a"),
            positive("barrel_length", "Length of the barrel between the heads.", "mm", "L_B"),
            positive("pressure", "Highest gauge pressure, also from peaks.", "bar", "p"),
            Param("rod_count", "Number of tie rods.", symbol="n", hard_min=2.0, whole=True),
            positive("stress_area", "Stress area of one rod at its thread, see mechanical/B-01.", "mm**2", "A_s"),
            positive("rod_length", "Free length of the rods between the nuts.", "mm", "L_S"),
            positive("preload", "Preload of one rod, see mechanical/B-02-long.", "kN", "F_V"),
            positive("yield_strength", "Yield strength of the rods.", "MPa", "R_e", required=False),
            positive(
                "rod_modulus",
                "Modulus of elasticity of the rods.",
                "MPa",
                "E_S",
                required=False,
                default=206000.0,
                default_reason="steel",
            ),
            positive(
                "barrel_modulus",
                "Modulus of elasticity of the barrel.",
                "MPa",
                "E_B",
                required=False,
                default=206000.0,
                default_reason="steel",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the barrel.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("rod_force", "Force in one rod at pressure.", "kN", "F_S"),
            Output("rod_stress", "Stress in the rod at pressure.", "MPa", "σ_S"),
            Output("yield_safety", "Yield strength over this stress.", "1", "S_F"),
            Output("stress_amplitude", "Alternating stress when the pressure comes and goes.", "MPa", "σ_a"),
            Output("residual_clamp", "Clamping force left between barrel and head.", "kN", "F_K"),
            Output("lift_off_pressure", "Pressure at which the head lifts off.", "bar", "p_ab"),
            Output("least_preload", "Preload of one rod at which the head just stays on.", "kN", "F_min"),
            Output("pressure_force", "Force of the pressure on the head.", "kN", "F"),
            Output("load_share", "Share of the pressure force that the rods feel.", "1", "Φ_p"),
            Output("stiffness_ratio", "Stiffness of the rods over that of rods and barrel.", "1", "Φ"),
        ),
        formulas=(
            "F = p·π·D²/4",
            "c_S = n·E_S·A_s/L_S, c_B = E_B·π·(D_a² − D²)/(4·L_B), Φ = c_S/(c_S + c_B)",
            "Φ_p = Φ·(1 − 2·ν)",
            "F_S = F_V + Φ_p·F/n, σ_S = F_S/A_s, σ_a = Φ_p·F/(2·n·A_s)",
            "F_K = n·F_V − (1 − Φ_p)·F",
            "p_ab = p·n·F_V/[(1 − Φ_p)·F], F_min = (1 − Φ_p)·F/n",
            "S_F = R_e/σ_S",
        ),
        assumptions=(
            ("The seal sits at the bore, so the pressure acts on the bore area."),
            ("All rods have the same preload, and the heads are stiff."),
            ("The rods are as thick as their thread over the whole length, which makes them a little too soft here."),
        ),
        limitations=(
            (
                "Tightening the rods by torque scatters the preload widely; use the lowest value for the lift-off "
                "and the highest for the stress."
            ),
            ("The heads bend and add a bending stress in the rods at the nuts."),
            ("Fatigue of the rolled threads has its own check, see mechanical/B-08."),
        ),
        sources=(TIE_RODS,),
        related=(
            "mechanical/F-3102",
            "mechanical/F-3105",
            "mechanical/F-3109",
            "mechanical/F-3002",
        ),
        formula=_formula,
    )
)
