"""mechanical/L-7003 — horizontal elastic response spectrum, EN 1998-1 3.2.2.2."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import (
    CUSTOM_PARAMS,
    GROUND_ACCELERATION,
    GROUND_TYPE,
    PERIOD,
    SPECTRUM_TYPE,
    damping_factor,
    elastic_spectrum,
    en1998_1,
    spectrum_shape,
)

CALC_ID = "mechanical/L-7003"


def _formula(v, ctx):
    shape = spectrum_shape(v, CALC_ID)
    eta = damping_factor(v["damping"])
    top = v["ground_acceleration"] * shape.soil
    acceleration = elastic_spectrum(v["period"], top, 2.5 * eta * top, shape)
    return {
        "spectral_acceleration": acceleration,
        "spectral_displacement": 1000.0 * acceleration * (v["period"] / (2.0 * math.pi)) ** 2,
        "ground_displacement": 25.0 * top * shape.t_c * shape.t_d,
        "damping_correction": eta,
        "plateau_acceleration": 2.5 * eta * top,
        "soil_factor_used": shape.soil,
        "tb_used": shape.t_b,
        "tc_used": shape.t_c,
        "td_used": shape.t_d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal elastic response spectrum (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Elastic spectral acceleration S_e(T) of EN 1998-1 for ground types A to E and both recommended spectrum "
            "types, with the damping correction η, the elastic displacement S_De(T) and the design ground displacement "
            "d_g."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "elastic response spectrum",
            "damping correction factor",
            "displacement spectrum",
            "soil factor",
            "欧标反应谱",
            "弹性反应谱",
            "阻尼修正系数 欧标",
            "弹性位移谱",
        ),  # fmt: skip
        inputs=(
            GROUND_ACCELERATION,
            GROUND_TYPE,
            SPECTRUM_TYPE,
            replace(PERIOD, hard_max=4.0),
            Param(
                "damping",
                "Viscous damping ratio in percent.",
                symbol="ξ",
                hard_min=0.0,
                hard_max=50.0,
                default=5.0,
                default_reason="Reference damping of the spectrum, η = 1.",
            ),
            *CUSTOM_PARAMS,
        ),
        outputs=(
            Output("spectral_acceleration", "Elastic spectral acceleration.", "m/s^2", "S_e"),
            Output("spectral_displacement", "Elastic spectral displacement.", "mm", "S_De"),
            Output("ground_displacement", "Design ground displacement.", "mm", "d_g"),
            Output("damping_correction", "Damping correction factor.", "1", "η"),
            Output("plateau_acceleration", "Acceleration on the constant branch.", "m/s^2", "S_e,max"),
            Output("soil_factor_used", "Soil factor.", "1", "S_used", intermediate=True),
            Output("tb_used", "Corner period B.", "s", "T_B,used", intermediate=True),
            Output("tc_used", "Corner period C.", "s", "T_C,used", intermediate=True),
            Output("td_used", "Corner period D.", "s", "T_D,used", intermediate=True),
        ),
        formulas=(
            "0 ≤ T ≤ T_B: S_e = a_g S [1 + T/T_B (2.5 η − 1)]",
            "T_B ≤ T ≤ T_C: S_e = 2.5 a_g S η",
            "T_C ≤ T ≤ T_D: S_e = 2.5 a_g S η T_C/T",
            "T_D ≤ T ≤ 4 s: S_e = 2.5 a_g S η T_C T_D/T²",
            "η = √(10/(5 + ξ)) ≥ 0.55",
            "S_De = S_e (T/2π)², d_g = 0.025 a_g S T_C T_D",
        ),
        assumptions=("Linear single-degree-of-freedom system with viscous damping.",),
        limitations=(
            "Periods above 4 s need Annex A of the code.",
            "Ground types S1 and S2 need a site study; enter its values with ground type custom.",
        ),
        sources=(
            en1998_1(
                "3.2.2.2, expressions (3.2) to (3.7), Tables 3.2 and 3.3; 3.2.2.4, expression (3.12)",
                "S, T_B, T_C and T_D of ground types A to E for the Type 1 and Type 2 spectra.",
            ),
        ),
        related=("mechanical/L-7002", "mechanical/L-7005", "mechanical/L-7006"),
        formula=_formula,
    )
)
