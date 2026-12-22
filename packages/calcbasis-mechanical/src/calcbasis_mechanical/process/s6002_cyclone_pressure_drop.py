"""mechanical/S-6002 — pressure loss of a gas cyclone."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import CYCLONE_GUIDE, CYCLONE_REVIEW, CYCLONE_VELOCITY, positive, share

CALC_ID = "mechanical/S-6002"


def _formula(v, ctx):
    d = v["body_diameter"] / 1000.0
    speed = v["gas_flow"] / 3600.0 / (v["inlet_height_ratio"] * v["inlet_width_ratio"] * d**2)
    heads = v["inlet_constant"] * v["inlet_height_ratio"] * v["inlet_width_ratio"] / v["outlet_ratio"] ** 2
    drop = heads * v["gas_density"] * speed**2 / 2.0
    if not 10.0 <= speed <= 30.0:
        ctx.warn("inlet_velocity", f"The inlet velocity is {speed:.3g} m/s; about 15 to 20 m/s is common.")
    return {
        "pressure_loss": drop,
        "velocity_heads": heads,
        "inlet_velocity": speed,
        "fan_power": drop * v["gas_flow"] / 3600.0 / v["fan_efficiency"] / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cyclone pressure loss (Shepherd-Lapple)",
        version="1.0.0",
        summary=(
            "Pressure that a gas cyclone takes, as a number of inlet velocity heads that follows from the inlet "
            "and outlet proportions, and the fan power it costs."
        ),
        keywords=(
            "cyclone pressure loss",
            "Shepherd-Lapple",
            "inlet velocity heads",
            "cyclone resistance",
            "fan power cyclone",
            "旋风分离器压降",
            "旋风除尘器阻力",
            "旋风阻力系数",
        ),
        inputs=(
            positive("gas_flow", "Gas flow through the cyclone.", "m**3/h", "Q"),
            positive("body_diameter", "Inside diameter of the cylindrical body.", "mm", "D"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            positive(
                "inlet_height_ratio",
                "Height of the inlet over the body diameter.",
                "1",
                "a",
                required=False,
                default=0.5,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "inlet_width_ratio",
                "Width of the inlet over the body diameter.",
                "1",
                "b",
                required=False,
                default=0.25,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "outlet_ratio",
                "Diameter of the gas outlet over the body diameter.",
                "1",
                "e",
                required=False,
                default=0.5,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "inlet_constant",
                "Constant of the inlet shape.",
                "1",
                "K_c",
                required=False,
                default=16.0,
                default_reason="tangential inlet",
            ),
            share(
                "fan_efficiency",
                "Efficiency of fan and motor together.",
                "η_f",
                required=False,
                default=0.6,
                default_reason="ordinary fan with its motor",
            ),
        ),
        outputs=(
            Output("pressure_loss", "Pressure loss of the cyclone.", "Pa", "Δp"),
            Output("velocity_heads", "Pressure loss in inlet velocity heads.", "1", "N_H"),
            Output("inlet_velocity", "Gas velocity in the inlet.", "m/s", "v_i"),
            Output("fan_power", "Fan power for this pressure loss.", "kW", "P"),
        ),
        formulas=(
            "v_i = Q/(a·b·D²)",
            "N_H = K_c·a·b/e²",
            "Δp = N_H·ρ_g·v_i²/2",
            "P = Δp·Q/η_f",
        ),
        assumptions=(("Tangential inlet; clean gas or a low dust load."),),
        limitations=(
            (
                "In a review of 98 cyclone designs this formula was within 30 % of the measured value in 45 % of "
                "the cases: allow a margin."
            ),
            ("The length of body and cone has no influence in this formula, though it has some in reality."),
        ),
        sources=(
            CYCLONE_GUIDE,
            CYCLONE_REVIEW,
            CYCLONE_VELOCITY,
        ),
        related=("mechanical/S-6001",),
        formula=_formula,
    )
)
