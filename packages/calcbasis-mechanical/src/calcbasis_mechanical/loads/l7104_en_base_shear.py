"""mechanical/L-7104 — seismic base shear by the lateral force method, EN 1998-1 4.3.3.2.2."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import Calculation, Output, Param, register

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

CALC_ID = "mechanical/L-7104"


def _formula(v, ctx):
    shape = spectrum_shape(v, CALC_ID)
    period = v["period"]
    value, floored = design_spectrum(
        period, v["ground_acceleration"], shape, v["behaviour_factor"], v["lower_bound_factor"]
    )
    limit = min(4.0 * shape.t_c, 2.0)
    if period > limit * (1.0 + 1e-9):
        ctx.warn(
            "period_above_limit",
            f"T_1 = {period:g} s is above min(4 T_C, 2 s) = {limit:g} s: the lateral force method does not apply, use a "
            "modal response spectrum analysis.",
        )
    if floored:
        ctx.warn("lower_bound_governs", "The design spectrum is at its lower bound β a_g.")
    factor = 0.85 if v["storeys"] > 2 and period <= 2.0 * shape.t_c * (1.0 + 1e-9) else 1.0
    shear = value * v["mass"] * factor
    return {
        "base_shear": shear,
        "base_shear_ratio": shear / (v["mass"] * GRAVITY),
        "design_acceleration": value,
        "mass_correction": factor,
        "period_limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear of a building, lateral force method (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Base shear F_b = S_d(T_1) m λ of a building by the lateral force method of EN 1998-1 4.3.3.2, with the "
            "correction factor λ chosen from the number of storeys and the period, and the check of the period limit."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "base shear",
            "lateral force method",
            "equivalent static",
            "Fb = Sd m λ",
            "欧标基底剪力",
            "欧标底部剪力",
            "侧向力法",
        ),  # fmt: skip
        inputs=(
            GROUND_ACCELERATION,
            GROUND_TYPE,
            SPECTRUM_TYPE,
            replace(PERIOD, description="Fundamental period of the building (mechanical/L-7103).", symbol="T_1"),
            BEHAVIOUR,
            Param(
                "mass",
                "Total mass above the foundation or a rigid basement in the seismic design situation (3.2.4(2)).",
                unit="t",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n", whole=True, hard_min=1.0),
            LOWER_BOUND,
            *CUSTOM_PARAMS,
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "kN", "F_b"),
            Output("base_shear_ratio", "Base shear over the weight.", "1", "F_b/(m g)"),
            Output("design_acceleration", "Design spectral acceleration.", "m/s^2", "S_d"),
            Output("mass_correction", "Correction factor.", "1", "λ"),
            Output("period_limit", "Largest period for the method.", "s", "T_lim"),
        ),
        formulas=(
            "F_b = S_d(T_1) m λ",
            "λ = 0.85 for T_1 ≤ 2 T_C and more than two storeys, otherwise 1.0",
            "T_1 ≤ min(4 T_C, 2.0 s)",
        ),
        assumptions=("The building meets the criteria for regularity in elevation (4.2.3.3).",),
        limitations=("One horizontal direction at a time; torsion and the vertical component are separate.",),
        sources=(
            en1998_1(
                "4.3.3.2.1(2), expression (4.4); 4.3.3.2.2(1), expression (4.5); 3.2.2.5, expressions (3.13) to (3.16)",
                "λ = 0.85 or 1.0; β = 0.2.",
            ),
        ),
        related=("mechanical/L-7103", "mechanical/L-7105", "mechanical/L-7006", "mechanical/L-8101"),
        formula=_formula,
    )
)
