"""mechanical/L-7005 — vertical response spectrum, EN 1998-1 3.2.2.3 and 3.2.2.5(5)."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import (
    BEHAVIOUR,
    GRAVITY,
    GROUND_ACCELERATION,
    LOWER_BOUND,
    PERIOD,
    SPECTRUM_TYPE,
    Shape,
    damping_factor,
    design_spectrum,
    elastic_spectrum,
    en1998_1,
)

CALC_ID = "mechanical/L-7005"
VERTICAL = {"type_1": 0.90, "type_2": 0.45}  # a_vg/a_g, Table 3.4
SHAPE = Shape(1.0, 0.05, 0.15, 1.0)


def _formula(v, ctx):
    ground = VERTICAL[v["spectrum_type"]] * v["ground_acceleration"]
    eta = damping_factor(v["damping"])
    design, floored = design_spectrum(v["period"], ground, SHAPE, v["behaviour_factor"], v["lower_bound_factor"])
    if floored:
        ctx.warn("lower_bound_governs", "The design spectrum is at its lower bound β a_vg.")
    if v["behaviour_factor"] > 1.5:
        ctx.warn("vertical_behaviour_factor", "q above 1.5 in the vertical direction must be justified (3.2.2.5(7)).")
    if ground > 0.25 * GRAVITY:
        ctx.warn(
            "vertical_component_needed",
            "a_vg is above 0.25 g: take the vertical component into account for spans of 20 m or more, cantilevers over "
            "5 m, prestressed members, beams supporting columns and base-isolated structures (4.3.3.5.2).",
        )
    return {
        "elastic_acceleration": elastic_spectrum(v["period"], ground, 3.0 * eta * ground, SHAPE),
        "design_acceleration": design,
        "vertical_ground_acceleration": ground,
        "damping_correction": eta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vertical seismic response spectrum (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Vertical elastic spectrum S_ve(T) and vertical design spectrum S_vd(T) of EN 1998-1 from the ratio "
            "a_vg/a_g of the spectrum type, with the check whether the vertical component must be considered."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "vertical seismic action",
            "vertical response spectrum",
            "avg",
            "欧标竖向地震",
            "竖向弹性反应谱",
            "竖向设计反应谱",
        ),  # fmt: skip
        inputs=(
            GROUND_ACCELERATION,
            SPECTRUM_TYPE,
            replace(PERIOD, description="Vertical vibration period.", hard_max=4.0),
            replace(
                BEHAVIOUR,
                description="Behaviour factor in the vertical direction.",
                default=1.5,
                default_reason="Upper value generally adopted by 3.2.2.5(6).",
            ),
            Param(
                "damping",
                "Viscous damping ratio in percent, for the elastic spectrum.",
                symbol="ξ",
                hard_min=0.0,
                hard_max=50.0,
                default=5.0,
                default_reason="Reference damping of the spectrum, η = 1.",
            ),
            LOWER_BOUND,
        ),
        outputs=(
            Output("elastic_acceleration", "Vertical elastic spectral acceleration.", "m/s^2", "S_ve"),
            Output("design_acceleration", "Vertical design spectral acceleration.", "m/s^2", "S_vd"),
            Output("vertical_ground_acceleration", "Vertical design ground acceleration.", "m/s^2", "a_vg"),
            Output("damping_correction", "Damping correction factor.", "1", "η"),
        ),
        formulas=(
            "a_vg = 0.90 a_g (Type 1), 0.45 a_g (Type 2)",
            "S_ve = a_vg [1 + T/T_B (3.0 η − 1)], 3.0 a_vg η, 3.0 a_vg η T_C/T, 3.0 a_vg η T_C T_D/T²",
            "S_vd = a_vg [2/3 + T/T_B (2.5/q − 2/3)], 2.5 a_vg/q, 2.5 a_vg/q T_C/T, 2.5 a_vg/q T_C T_D/T² ≥ β a_vg",
            "T_B = 0.05 s, T_C = 0.15 s, T_D = 1.0 s",
        ),
        assumptions=("The vertical spectrum does not depend on the ground type.",),
        limitations=("Not for ground types S1 and S2, nor for periods above 4 s.",),
        sources=(
            en1998_1(
                "3.2.2.3, expressions (3.8) to (3.11), Table 3.4; 3.2.2.5(5) to (7); 4.3.3.5.2(1)",
                "Amplification 3.0 for the elastic spectrum; S = 1.0 and a_vg in place of a_g for the design spectrum.",
            ),
        ),
        related=("mechanical/L-7003", "mechanical/L-7006"),
        formula=_formula,
    )
)
