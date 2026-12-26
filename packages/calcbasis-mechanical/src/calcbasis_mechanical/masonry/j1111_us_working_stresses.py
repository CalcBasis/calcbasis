"""mechanical/J-1111 — american reinforced masonry: allowable stresses and modular ratio (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    PSI,
    US_LOADS,
    US_SCOPE,
    US_STEEL_MODULUS,
    US_STEEL_STRESS,
    US_STRENGTH,
    root_stress,
    scope_error,
    tm5809,
    us_flexure_stress,
    us_modulus,
    us_rise,
    us_shear_stress,
)

CALC_ID = "mechanical/J-1111"


def _formula(v, ctx):
    strength, rise = v["masonry_strength"], us_rise(v)
    slender = 1000.0 * v["wall_height"] / (40.0 * v["nominal_thickness"])
    if slender >= 1.0:
        raise scope_error(CALC_ID, "the wall is 40 times as high as thick or more.", "Use a thicker wall.")
    factor = 1.0 - slender**3
    modulus = us_modulus(strength)
    modular = US_STEEL_MODULUS / modulus
    ratio = US_STEEL_STRESS / us_flexure_stress(strength)
    return {
        "axial_stress": 0.20 * strength * factor * rise,
        "height_factor": factor,
        "flexural_stress": us_flexure_stress(strength) * rise,
        "shear_stress": us_shear_stress(strength) * rise,
        "shear_stress_with_steel": min(root_stress(strength, 3.0), 120.0 * PSI) * rise,
        "bearing_stress": min(0.25 * strength, 900.0 * PSI) * rise,
        "local_bearing_stress": min(0.30 * strength, 1050.0 * PSI) * rise,
        "steel_stress": US_STEEL_STRESS * rise,
        "elastic_modulus": modulus,
        "shear_modulus": 0.4 * modulus,
        "modular_ratio": modular,
        "balanced_ratio": modular / (2.0 * ratio * (modular + ratio)),
        "rupture_stress": root_stress(strength, 2.5),
    }


register(
    Calculation(
        id=CALC_ID,
        name="American reinforced masonry: allowable stresses and modular ratio (US manual, 1992)",
        version="1.0.0",
        summary="Allowable stresses, moduli and the balanced share of steel for reinforced masonry by working stresses, from the compressive strength of the masonry.",
        keywords=(
            "working stress design",
            "allowable stress",
            "allowable stresses",
            "hollow block",
            "psi",
            "modular ratio",
            "balanced steel ratio",
            "容许应力",
            "弹性模量比",
            "工作应力法",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            US_STRENGTH,
            US_LOADS,
            Param(
                "wall_height", "Clear height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "nominal_thickness",
                "Nominal thickness of the wall, for example 8 inch for a block of 7 5/8 inch.",
                unit="mm",
                symbol="t_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("axial_stress", "Allowable axial stress of the wall at mid-height.", "MPa", "F_a"),
            Output("height_factor", "Factor for the height of the wall.", "1", "R"),
            Output("flexural_stress", "Allowable compressive stress in bending.", "MPa", "F_b"),
            Output("shear_stress", "Allowable shear stress of a flexural member without shear steel.", "MPa", "F_v"),
            Output(
                "shear_stress_with_steel",
                "Allowable shear stress of a flexural member whose steel carries all the shear.",
                "MPa",
                "F_vs",
            ),
            Output("bearing_stress", "Allowable bearing stress on the full area.", "MPa", "F_br"),
            Output("local_bearing_stress", "Allowable bearing stress on a third of the area or less.", "MPa", "F_bl"),
            Output("steel_stress", "Allowable stress of Grade 60 bars.", "MPa", "F_s"),
            Output("elastic_modulus", "Modulus of elasticity of the masonry.", "MPa", "E_m"),
            Output("shear_modulus", "Shear modulus of the masonry.", "MPa", "E_v"),
            Output("modular_ratio", "Modular ratio.", "1", "n"),
            Output(
                "balanced_ratio",
                "Share of steel at which steel and masonry reach their allowable stresses together.",
                "1",
                "p_e",
            ),
            Output("rupture_stress", "Modulus of rupture, for deflections.", "MPa", "f_r"),
        ),
        formulas=(
            "F_a = 0.20·f_m·R, R = 1 - (h/(40·t_n))³",
            "F_b = f_m/3, F_v = 1.0·√f_m, F_vs = 3.0·√f_m, f_r = 2.5·√f_m (psi)",
            "p_e = n/(2·(F_s/F_b)·(n + F_s/F_b)), n = E_s/E_m, E_m = 1000·f_m",
        ),
        assumptions=(
            "Upper limits of Table 5-7 apply: 900 psi in bending, 50 and 120 psi in shear, 900 and 1050 psi in bearing and 3,000,000 psi for the modulus.",
            "Grade 60 bars: 24,000 psi allowed. Modulus of steel 29,000,000 psi.",
            "Wind or an earthquake raises the stresses by the factor 1.33.",
        ),
        limitations=(
            US_SCOPE,
            "At the top and the foot of a wall buckling is no concern, and the factor R is then 1.",
            "Shear walls have their own allowable shear stresses, see mechanical/J-3603, and so have columns, see mechanical/J-3605.",
        ),
        sources=(
            tm5809(
                "5-4, 5-5, Tables 5-7 and 5-8",
                "Allowable stresses with their upper limits, equations 5-7, 5-11, 5-24 and 5-25.",
            ),
        ),
        related=(
            "mechanical/J-3601",
            "mechanical/J-3602",
            "mechanical/J-1112",
        ),
        formula=_formula,
    )
)
