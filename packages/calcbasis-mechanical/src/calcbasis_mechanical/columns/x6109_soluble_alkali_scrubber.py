"""mechanical/X-6109 — sulfur dioxide with ammonia or soda."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive

CALC_ID = "mechanical/X-6109"


SALTS = own(
    "Stoichiometry of sulfur dioxide with soluble alkali",
    "Two moles of base or one of carbonate for each mole of sulfur dioxide, half a mole of oxygen for the sulfate.",
)
# moles per mole of sulfur dioxide, molar masses of reagent, sulfite and sulfate, carbon dioxide set free
REAGENTS = {
    "ammonia": (2.0, 17.031, 116.14, 132.14, 0.0),
    "sodium_hydroxide": (2.0, 39.997, 126.04, 142.04, 0.0),
    "sodium_carbonate": (1.0, 105.99, 126.04, 142.04, 44.01),
}


def _formula(v, ctx):
    need, mass, sulfite, sulfate, free = REAGENTS[v["reagent"]]
    removed = v["removal"] * v["sulfur_dioxide"]
    n, done = removed / 64.06, v["oxidation"]
    reagent = v["reagent_ratio"] * need * n * mass / v["reagent_content"]
    salts = (1.0 - done) * n * sulfite, done * n * sulfate
    return {
        "removed": removed,
        "reagent_flow": reagent,
        "sulfite": salts[0],
        "sulfate": salts[1],
        "oxidation_air": done * n * 16.0 / (0.2314 * v["oxygen_use"]),
        "bleed": sum(salts) / v["salt_content"],
        "carbon_dioxide": n * free,
        "reagent_per_sulfur_dioxide": reagent / removed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sulfur dioxide scrubber with ammonia, caustic soda or soda ash: balance",
        version="1.0.0",
        summary=(
            "Reagent, salts, air for oxidation and bleed of a scrubber that removes sulfur dioxide with ammonia, "
            "sodium hydroxide or sodium carbonate."
        ),
        keywords=(
            "ammonia desulfurization balance",
            "sodium scrubber sulfur dioxide",
            "ammonium sulfate production",
            "caustic scrubber SO2 consumption",
            "soda ash scrubber",
            "氨法脱硫 物料平衡",
            "钠碱法脱硫",
            "硫酸铵 产量",
            "脱硫 氨耗",
            "亚硫酸钠 硫酸钠",
        ),
        inputs=(
            positive("sulfur_dioxide", "Sulfur dioxide in the gas.", "kg/h", "m_1"),
            inner_fraction("removal", "Part of it that is removed.", "η"),
            Param("reagent", "Alkali.", kind="choice", choices=("ammonia", "sodium_hydroxide", "sodium_carbonate")),
            Param(
                "reagent_ratio",
                "Reagent used over the reagent bound in the salts.",
                symbol="r_R",
                default=1.0,
                default_reason="no loss",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "reagent_content",
                "Mass fraction of the reagent as delivered.",
                symbol="w_R",
                default=1.0,
                default_reason="pure",
                hard_min=0.01,
                hard_max=1.0,
            ),
            fraction(
                "oxidation",
                "Part of the sulfite that is oxidized to sulfate.",
                "ψ",
                default=1.0,
                default_reason="forced oxidation",
            ),
            Param(
                "oxygen_use",
                "Part of the oxygen blown in that is used.",
                symbol="ε_O",
                default=0.3,
                default_reason="a value to start with",
                hard_min=0.01,
                hard_max=1.0,
            ),
            Param(
                "salt_content",
                "Mass fraction of the salts in the bleed.",
                symbol="w_S",
                default=0.2,
                default_reason="a value to start with",
                hard_min=0.001,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("removed", "Sulfur dioxide removed.", "kg/h", "m_2"),
            Output("reagent_flow", "Reagent as delivered.", "kg/h", "m_R"),
            Output("sulfite", "Sulfite salt formed.", "kg/h", "m_3"),
            Output("sulfate", "Sulfate salt formed.", "kg/h", "m_4"),
            Output("oxidation_air", "Air for the oxidation, dry.", "kg/h", "m_A"),
            Output("bleed", "Solution that must leave.", "kg/h", "m_B"),
            Output("carbon_dioxide", "Carbon dioxide set free.", "kg/h", "m_C"),
            Output("reagent_per_sulfur_dioxide", "Reagent as delivered over sulfur dioxide removed.", "1", "g_R"),
        ),
        formulas=(
            "m_2 = η·m_1, n = m_2/64.06",
            "m_R = r_R·z·n·M_R/w_R; ammonia: z = 2, M_R = 17.031; hydroxide: 2, 39.997; carbonate: 1, 105.99",
            "m_3 = (1 − ψ)·n·M_3; 116.14 for ammonium, 126.04 for sodium",
            "m_4 = ψ·n·M_4; 132.14 for ammonium, 142.04 for sodium",
            "m_A = ψ·n·16.00/(0.2314·ε_O)",
            "m_B = (m_3 + m_4)/w_S",
            "m_C = n·44.01 with carbonate, else 0",
            "g_R = m_R/m_2",
        ),
        assumptions=(
            "All salts are neutral sulfite or sulfate, without water of crystallization.",
            "Other acids in the gas are left out.",
        ),
        limitations=(
            (
                "At the pH of a scrubber part of the salt is hydrogen sulfite, which needs only half the alkali: the "
                "count is on the safe side."
            ),
            "Ammonia slip and aerosol are not covered.",
            "With limestone use mechanical/X-6103.",
        ),
        sources=(SALTS,),
        related=(
            "mechanical/X-6101",
            "mechanical/X-6103",
            "mechanical/X-6105",
            "mechanical/X-6106",
        ),
        formula=_formula,
    )
)
