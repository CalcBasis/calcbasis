"""mechanical/U-4104 — axial dispersion in laminar pipe flow."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MODELS_CHAPTER, own, positive, scope_error

CALC_ID = "mechanical/U-4104"


def _formula(v, ctx):
    radius, u, dm = v["diameter"] / 2000.0, v["velocity"], v["diffusivity"]
    total = dm + (u * radius) ** 2 / (48.0 * dm)
    across = radius**2 / (14.681970642 * dm)
    out = {
        "dispersion": total,
        "enhancement": total / dm,
        "best_velocity": math.sqrt(48.0) * dm / radius,
        "radial_time": across,
        "length_needed": 5.0 * u * across,
    }
    if v["length"] is not None:
        tau, pe = v["length"] / u, u * v["length"] / total
        out |= {"residence_time": tau, "peclet": pe, "spread": tau * math.sqrt(2.0 / pe)}
        if v["length"] < out["length_needed"]:
            ctx.warn("tube_too_short", "The tube is too short for the model: the middle of the flow runs ahead.")
        if pe < 10.0:
            ctx.warn(
                "wide_spread", "The Peclet number is low, so the pulse is not symmetrical and the spread is a guess."
            )
    if v["kinematic_viscosity"] is not None:
        re = 2.0 * radius * u / (v["kinematic_viscosity"] * 1e-6)
        out["reynolds"] = re
        if re > 2100.0:
            raise scope_error(CALC_ID, f"the flow is not laminar at Re = {re:.0f}.", "Lower the velocity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taylor-Aris dispersion: spread along a tube with laminar flow",
        version="1.0.0",
        summary=(
            "Coefficient of axial dispersion of laminar flow in a round tube from the velocity, the diameter and "
            "the molecular diffusion, the Peclet number for a length, and a check that the tube is long enough "
            "for it."
        ),
        keywords=(
            "Taylor-Aris dispersion",
            "Taylor dispersion coefficient",
            "laminar flow axial dispersion",
            "microreactor dispersion",
            "band broadening tube",
            "泰勒-阿里斯扩散",
            "泰勒扩散",
            "层流轴向扩散系数",
            "微通道反应器返混",
            "圆管弥散",
        ),
        inputs=(
            positive("diameter", "Inner diameter of the tube.", "mm", "d"),
            positive("velocity", "Mean velocity.", "m/s", "u"),
            positive("diffusivity", "Molecular diffusion coefficient.", "m**2/s", "D_m"),
            positive("length", "Length of the tube.", "m", "L", required=False),
            positive(
                "kinematic_viscosity",
                "Kinematic viscosity, to check that the flow is laminar.",
                "mm**2/s",
                "ν",
                required=False,
            ),
        ),
        outputs=(
            Output("dispersion", "Coefficient of axial dispersion.", "m**2/s", "D_a"),
            Output("enhancement", "Dispersion over molecular diffusion.", "1", "R_D"),
            Output("best_velocity", "Velocity with the least spread over a given length.", "m/s", "u_o"),
            Output("peclet", "Peclet number of the tube, u·L/D_a.", "1", "Pe"),
            Output("residence_time", "Residence time.", "s", "τ"),
            Output(
                "radial_time", "Time that diffusion takes to even out the concentration across the tube.", "s", "t_r"
            ),
            Output("length_needed", "Shortest tube for which the model holds.", "m", "L_n"),
            Output("spread", "Standard deviation of a pulse at the end of the tube, in time.", "s", "σ"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
        ),
        formulas=(
            "D_a = D_m + u²·R²/(48·D_m), R = d/2, R_D = D_a/D_m",
            "u_o = √48·D_m/R",
            "τ = L/u, Pe = u·L/D_a, σ = τ·√(2/Pe)",
            "t_r = R²/(14.68·D_m), L_n = 5·u·t_r",
            "Re = u·d/ν",
        ),
        assumptions=(
            "Developed laminar flow in a straight round tube.",
            (
                "The slowest uneven pattern across the tube fades with the first zero 3.8317 of the Bessel function "
                "J_1: 3.8317² = 14.68. Five such times leave less than 1 % of it."
            ),
        ),
        limitations=(
            (
                "In shorter tubes the fluid in the middle runs ahead undisturbed; then use the laminar tube of "
                "mechanical/U-4003."
            ),
            ("Coils and bends mix the flow and lower the dispersion. For turbulent flow the formula does not hold."),
        ),
        sources=(
            MODELS_CHAPTER,
            own(
                "Decay of differences across the tube",
                "The time follows from the diffusion equation in a circle with a closed edge.",
            ),
        ),
        related=(
            "mechanical/U-4102",
            "mechanical/U-4103",
            "mechanical/U-4003",
        ),
        formula=_formula,
    )
)
