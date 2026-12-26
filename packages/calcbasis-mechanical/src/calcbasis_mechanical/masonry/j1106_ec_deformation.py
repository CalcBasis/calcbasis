"""mechanical/J-1106 — stiffness, creep and movement of masonry (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996

CALC_ID = "mechanical/J-1106"


# Table of 3.7.4: creep coefficient, moisture movement in mm/m, thermal coefficient in 1e-6 1/K, each as low, high
_USUAL = {
    "clay": ((0.5, 1.5), (-0.2, 1.0), (4.0, 8.0)),
    "calcium_silicate": ((1.0, 2.0), (-0.4, -0.1), (7.0, 11.0)),
    "dense_concrete": ((1.0, 2.0), (-0.6, -0.1), (6.0, 12.0)),
    "lightweight_concrete": ((1.0, 3.0), (-1.0, -0.2), (6.0, 12.0)),
    "aerated_concrete": ((0.5, 1.5), (-0.4, 0.2), (7.0, 9.0)),
    "igneous_stone": (None, (-0.4, 0.7), (5.0, 9.0)),
    "sedimentary_stone": (None, (-0.4, 0.7), (2.0, 7.0)),
    "metamorphic_stone": (None, (-0.4, 0.7), (1.0, 18.0)),
}


def _outside(value, pair) -> bool:
    return not pair[0] - 1e-9 <= value <= pair[1] + 1e-9


def _formula(v, ctx):
    creep, moisture, thermal = _USUAL[v["masonry"]]
    modulus = v["modulus_ratio"] * v["characteristic_strength"]
    long_term = modulus / (1.0 + v["creep_coefficient"])
    load = 1000.0 * v["stress"] / long_term
    warm = 1000.0 * v["thermal_coefficient"] * v["temperature_change"]
    if creep and _outside(v["creep_coefficient"], creep):
        ctx.warn("unusual_creep", "The creep coefficient lies outside the range of the code for this masonry.")
    if v["moisture_strain"] and _outside(v["moisture_strain"], moisture):
        ctx.warn("unusual_moisture", "The moisture movement lies outside the range of the code for this masonry.")
    if v["thermal_coefficient"] and _outside(1e6 * v["thermal_coefficient"], thermal):
        ctx.warn("unusual_thermal", "The thermal coefficient lies outside the range of the code for this masonry.")
    out = {
        "modulus": modulus,
        "long_term_modulus": long_term,
        "shear_modulus": 0.4 * modulus,
        "movement": v["length"] * (v["moisture_strain"] + warm - load),
        "load_strain": load,
        "lowest_moisture": moisture[0],
        "highest_moisture": moisture[1],
        "lowest_thermal": 1e-6 * thermal[0],
        "highest_thermal": 1e-6 * thermal[1],
    }
    if creep:
        out |= {"lowest_creep": creep[0], "highest_creep": creep[1]}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness, creep and movement of masonry (Eurocode 6)",
        version="1.0.0",
        summary="Short term, long term and shear modulus of masonry, and the change in length of a wall under load, moisture and temperature.",
        keywords=(
            "modulus of elasticity",
            "shear modulus",
            "creep coefficient",
            "moisture expansion",
            "shrinkage",
            "thermal expansion",
            "movement joint",
            "砌体弹性模量",
            "剪切模量",
            "徐变系数",
            "湿胀干缩",
            "线膨胀系数",
            "伸缩缝",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "masonry",
                "Material of the units. dense_concrete also stands for manufactured stone.",
                kind="choice",
                choices=(
                    "clay",
                    "calcium_silicate",
                    "dense_concrete",
                    "lightweight_concrete",
                    "aerated_concrete",
                    "igneous_stone",
                    "sedimentary_stone",
                    "metamorphic_stone",
                ),
            ),
            Param(
                "characteristic_strength",
                "Characteristic compressive strength of the masonry (mechanical/J-1101).",
                unit="MPa",
                symbol="f_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_ratio",
                "Elastic modulus over characteristic strength.",
                symbol="K_E",
                required=False,
                default=1000.0,
                default_reason="the value that EN 1996-1-1 recommends",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "creep_coefficient",
                "Final creep coefficient. The results show the usual range.",
                symbol="φ",
                hard_min=0.0,
            ),
            Param(
                "length",
                "Length or height of the wall for the movement.",
                unit="m",
                symbol="L",
                required=False,
                default=1.0,
                default_reason="movement per metre",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress",
                "Permanent compressive stress along that length.",
                unit="MPa",
                symbol="σ",
                required=False,
                default=0.0,
                default_reason="no permanent stress",
                hard_min=0.0,
            ),
            Param(
                "moisture_strain",
                "Final moisture movement in mm per metre: plus for expansion, minus for shrinkage.",
                unit="mm/m",
                symbol="ε_m",
                required=False,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "thermal_coefficient",
                "Coefficient of thermal expansion, for example 6e-6 1/K.",
                unit="1/K",
                symbol="α_t",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "temperature_change",
                "Change of temperature: plus for warmer.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                default=0.0,
                default_reason="left out",
            ),
        ),
        outputs=(
            Output("modulus", "Short term elastic modulus.", "MPa", "E"),
            Output("long_term_modulus", "Long term elastic modulus.", "MPa", "E_lt"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
            Output("movement", "Change in length: plus for longer.", "mm", "u_L"),
            Output("load_strain", "Shortening under the permanent stress with creep.", "mm/m", "ε_σ"),
            Output(
                "lowest_creep", "Low end of the usual creep coefficients; not given for natural stone.", "1", "φ_min"
            ),
            Output("highest_creep", "High end of them.", "1", "φ_max"),
            Output("lowest_moisture", "Low end of the usual moisture movements.", "mm/m", "ε_min"),
            Output("highest_moisture", "High end of them.", "mm/m", "ε_max"),
            Output("lowest_thermal", "Low end of the usual thermal coefficients.", "1/K", "α_min"),
            Output("highest_thermal", "High end of them.", "1/K", "α_max"),
        ),
        formulas=(
            "E = K_E·f_k, G = 0.4·E",
            "E_lt = E/(1 + φ)",
            "ε_σ = σ/E_lt",
            "u_L = L·(ε_m + α_t·ΔT − ε_σ)",
        ),
        assumptions=(
            "The wall is free to move; nothing holds its ends.",
            "The stress is permanent and stays in the elastic range.",
        ),
        limitations=(
            EC_SCOPE,
            "Test results or national values are better than the ranges of the code, which are wide.",
            "Natural stone creeps very little; the code gives no figure for it.",
            "A wall that is held cannot move and gets stresses instead; they are not in the result.",
        ),
        sources=(
            en1996("3.7.2, 3.7.3", "Elastic modulus, equation 3.8 for the long term, and the shear modulus."),
            en1996("3.7.4", "Table with the ranges of creep, moisture movement and thermal expansion."),
        ),
        related=(
            "mechanical/J-1101",
            "mechanical/J-1307",
            "mechanical/J-2401",
        ),
        formula=_formula,
    )
)
