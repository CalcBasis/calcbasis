"""mechanical/R-1105 — Concrete under lasting load: effective and age-adjusted modulus."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    en1992,
)
from ._beam import (
    statics,
)
from ._prestress import signed

CALC_ID = "mechanical/R-1105"


def _formula(v, ctx):
    modulus, creep, ageing = v["elastic_modulus"], v["creep_coefficient"], v["ageing_factor"]
    slow = modulus / (1.0 + creep)
    adjusted = modulus / (1.0 + ageing * creep)
    first, more = v["stress"], v["added_stress"]
    parts = (1000.0 * first / modulus, 1000.0 * first * creep / modulus, 1000.0 * more / adjusted)
    return {
        "effective_modulus": slow,
        "adjusted_modulus": adjusted,
        "total_strain": sum(parts) + v["shrinkage"],
        "elastic_strain": parts[0],
        "creep_strain": parts[1],
        "added_strain": parts[2],
        "relaxed_share": 100.0 * (1.0 - creep / (1.0 + ageing * creep)),
        "relaxed_stress": first * (1.0 - creep / (1.0 + ageing * creep)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Concrete under lasting load: effective and age-adjusted modulus",
        version="1.0.0",
        summary="Strain of concrete under a constant and a slowly growing stress, and the stress that is left when a strain is held, with the effective modulus and the age-adjusted modulus.",
        keywords=(
            "effective modulus",
            "age-adjusted effective modulus",
            "ageing coefficient",
            "creep",
            "relaxation",
            "AAEM",
            "long-term strain",
            "有效模量法",
            "龄期调整有效模量法",
            "老化系数",
            "徐变",
            "应力松弛",
        ),
        inputs=(
            positive("elastic_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c"),
            not_negative("creep_coefficient", "Creep coefficient for the time of interest.", "1", "φ"),
            positive("stress", "Stress that comes on at once and stays. Compression is positive.", "MPa", "σ_0"),
            signed(
                "added_stress",
                "Change of stress that comes on slowly, for example from shrinkage or a loss of prestress. Negative if the stress falls.",
                "MPa",
                "Δσ",
                0.0,
                "no change of stress",
            ),
            Param(
                "ageing_factor",
                "Ageing coefficient. It is lower than 1 because stress that comes late creeps less.",
                unit="1",
                symbol="χ",
                default=0.8,
                default_reason="value inside Expression (5.46) of EN 1992-1-1",
                hard_min=0.5,
                hard_max=1.0,
            ),
            zero("shrinkage", "Free shrinkage strain up to this time.", "mm/m", "ε_cs", "no shrinkage"),
        ),
        outputs=(
            Output("effective_modulus", "Effective modulus for a constant stress.", "MPa", "E_eff"),
            Output("adjusted_modulus", "Age-adjusted modulus for a stress that grows slowly.", "MPa", "E_adj"),
            Output("total_strain", "Strain at the end.", "mm/m", "ε"),
            Output("relaxed_stress", "Stress that is left if the first strain is held from the start.", "MPa", "σ_r"),
            Output("relaxed_share", "This stress over the first stress.", "percent", "R"),
            Output("elastic_strain", "Strain at the start.", "mm/m", "ε_el"),
            Output("creep_strain", "Creep from the constant stress.", "mm/m", "ε_cc"),
            Output("added_strain", "Strain from the change of stress.", "mm/m", "ε_Δ"),
        ),
        formulas=(
            "E_eff = E_c/(1 + φ)",
            "E_adj = E_c/(1 + χ·φ)",
            "ε = σ_0/E_eff + Δσ/E_adj + ε_cs",
            "σ_r = σ_0·(1 − φ/(1 + χ·φ))",
        ),
        assumptions=(
            "Creep grows in line with the stress, which holds up to about 40 to 45 % of the strength.",
            "The held strain is that of the first loading. The falling stress counts as a change Δσ with the age-adjusted modulus.",
            "The creep coefficient refers to the modulus that is entered.",
        ),
        limitations=(
            "For plain concrete. In a reinforced section the bars take over a part of the stress.",
            "The ageing coefficient lies mostly between 0.6 and 0.9. It is smaller for young concrete.",
        ),
        sources=(
            en1992("7.4.3 (5)", "Effective modulus, Expression (7.20)."),
            en1992("5.10.6 (2)", "Ageing coefficient of 0.8 inside Expression (5.46)."),
            statics,
        ),
        related=(
            "mechanical/R-1101",
            "mechanical/R-1102",
            "mechanical/R-1106",
        ),
        formula=_formula,
    )
)
