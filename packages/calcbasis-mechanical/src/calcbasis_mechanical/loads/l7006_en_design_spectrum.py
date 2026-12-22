"""mechanical/L-7006 — horizontal design spectrum, EN 1998-1 3.2.2.5."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en_seismic import (
    BEHAVIOUR,
    CUSTOM_PARAMS,
    GRAVITY,
    GROUND_ACCELERATION,
    GROUND_TYPE,
    LOWER_BOUND,
    PERIOD,
    SPECTRUM_TYPE,
    design_spectrum,
    en1998_1,
    spectrum_shape,
)

CALC_ID = "mechanical/L-7006"


def _formula(v, ctx):
    shape = spectrum_shape(v, CALC_ID)
    ground, q = v["ground_acceleration"], v["behaviour_factor"]
    value, floored = design_spectrum(v["period"], ground, shape, q, v["lower_bound_factor"])
    if floored:
        ctx.warn("lower_bound_governs", "The design spectrum is at its lower bound β a_g.")
    return {
        "design_acceleration": value,
        "seismic_coefficient": value / GRAVITY,
        "plateau_acceleration": 2.5 / q * ground * shape.soil,
        "soil_factor_used": shape.soil,
        "tb_used": shape.t_b,
        "tc_used": shape.t_c,
        "td_used": shape.t_d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal design spectrum with behaviour factor (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Design spectral acceleration S_d(T) of EN 1998-1 3.2.2.5 for elastic analysis, from the ground "
            "acceleration, ground type, spectrum type and behaviour factor q, with the lower bound β a_g."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "design spectrum",
            "behaviour factor",
            "Sd(T)",
            "欧标设计反应谱",
            "性能系数 q",
            "欧标地震影响系数",
        ),  # fmt: skip
        inputs=(GROUND_ACCELERATION, GROUND_TYPE, SPECTRUM_TYPE, PERIOD, BEHAVIOUR, LOWER_BOUND, *CUSTOM_PARAMS),
        outputs=(
            Output("design_acceleration", "Design spectral acceleration.", "m/s^2", "S_d"),
            Output("seismic_coefficient", "Design spectral acceleration over gravity.", "1", "S_d/g"),
            Output("plateau_acceleration", "Acceleration on the constant branch.", "m/s^2", "S_d,max"),
            Output("soil_factor_used", "Soil factor.", "1", "S_used", intermediate=True),
            Output("tb_used", "Corner period B.", "s", "T_B,used", intermediate=True),
            Output("tc_used", "Corner period C.", "s", "T_C,used", intermediate=True),
            Output("td_used", "Corner period D.", "s", "T_D,used", intermediate=True),
        ),
        formulas=(
            "0 ≤ T ≤ T_B: S_d = a_g S [2/3 + T/T_B (2.5/q − 2/3)]",
            "T_B ≤ T ≤ T_C: S_d = 2.5 a_g S/q",
            "T_C ≤ T ≤ T_D: S_d = 2.5 a_g S/q · T_C/T ≥ β a_g",
            "T_D ≤ T: S_d = 2.5 a_g S/q · T_C T_D/T² ≥ β a_g",
        ),
        assumptions=("The behaviour factor already includes damping other than 5 %.",),
        limitations=(
            "Not for structures with base isolation or energy dissipation systems (3.2.2.5(8)).",
            "The behaviour factor is an input; Sections 5 to 9 give its upper limits.",
        ),
        sources=(
            en1998_1(
                "3.2.2.5, expressions (3.13) to (3.16); Tables 3.2 and 3.3",
                "Lower bound factor β = 0.2.",
            ),
        ),
        related=("mechanical/L-7003", "mechanical/L-7104", "mechanical/V-6403"),
        formula=_formula,
    )
)
