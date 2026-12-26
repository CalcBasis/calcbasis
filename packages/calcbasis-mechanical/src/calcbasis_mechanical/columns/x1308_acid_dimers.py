"""mechanical/X-1308 — carboxylic acid dimers in the vapour."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive

CALC_ID = "mechanical/X-1308"


THEORY = own(
    "Chemical theory of the vapour of carboxylic acids",
    "Balance of the acid over single molecules and pairs together with the sum of the partial pressures.",
)


def _single(constant: float, share: float, pressure: float) -> float:
    """Partial pressure of the single molecules over the pressure of the acid counted without pairs."""
    return 2.0 / (1.0 + math.sqrt(1.0 + 4.0 * constant * (2.0 - share) * share * pressure))


def _formula(v, ctx):
    pressure, share, constant = v["pressure"], v["acid_fraction"], v["dimer_constant"]
    acid = _single(constant, share, pressure)
    single = acid * share * pressure
    pairs = constant * single * single
    out = {
        "monomer_pressure": single,
        "dimer_pressure": pairs,
        "paired_share": 200.0 * pairs / (single + 2.0 * pairs),
        "acid_fugacity_coefficient": acid,
        "compressibility_factor": pressure / (pressure + pairs),
    }
    if share < 1.0:
        # The other components fill the rest: (1 − y_1)·(P + p_D)
        out["other_fugacity_coefficient"] = 1.0 + pairs / pressure
    if v["vapor_pressure"] is not None:
        pure = _single(constant, 1.0, v["vapor_pressure"])
        out["k_value"] = v["activity_coefficient"] * v["vapor_pressure"] * pure / (acid * pressure)
        out["deviation"] = 100.0 * (pure / acid - 1.0)
    if pressure > 1000.0:
        ctx.warn(
            "high_pressure", "Above 10 bar the molecules also hinder each other: the ideal gas laws no longer hold."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pairs of acid molecules in the vapour: effect on the equilibrium of carboxylic acids",
        version="1.0.0",
        summary=(
            "Carboxylic acids such as acetic acid form pairs in the vapour even at low pressure. This gives the "
            "share of pairs, the fugacity coefficients of the acid and of the other vapour, and the corrected "
            "equilibrium constant."
        ),
        keywords=(
            "acetic acid dimerization",
            "vapour phase association",
            "carboxylic acid vapour liquid equilibrium",
            "chemical theory fugacity",
            "dimer vapour",
            "羧酸 缔合",
            "乙酸 二聚",
            "气相缔合",
            "二聚体",
            "醋酸 汽液平衡",
        ),
        inputs=(
            positive("pressure", "Pressure of the vapour (absolute).", "kPa", "P"),
            Param(
                "acid_fraction",
                "Mole fraction of the acid in the vapour, counted as single molecules.",
                unit="1",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "dimer_constant",
                "Equilibrium constant of the pairs p_D/p_M² at the temperature of the vapour.",
                "1/kPa",
                "K_D",
                hard_max=1e9,
            ),
            positive(
                "vapor_pressure", "Vapour pressure of the pure acid at this temperature.", "kPa", "p_s", required=False
            ),
            positive(
                "activity_coefficient",
                "Activity coefficient of the acid in the liquid.",
                "1",
                "γ_1",
                default=1.0,
                default_reason="ideal liquid",
                hard_max=1e6,
            ),
        ),
        outputs=(
            Output("monomer_pressure", "Partial pressure of the single acid molecules.", "kPa", "p_M"),
            Output("dimer_pressure", "Partial pressure of the pairs.", "kPa", "p_D"),
            Output("paired_share", "Share of the acid molecules that are bound in pairs.", "%", "η_D"),
            Output("acid_fugacity_coefficient", "Fugacity coefficient of the acid.", "1", "φ_1"),
            Output("other_fugacity_coefficient", "Fugacity coefficient of the other components.", "1", "φ_2"),
            Output("compressibility_factor", "Volume over the volume of an ideal gas without pairs.", "1", "Z"),
            Output("k_value", "Equilibrium constant y/x of the acid with the pairs.", "1", "K_1"),
            Output(
                "deviation", "Deviation of this constant from Raoult with the same activity coefficient.", "%", "δ_K"
            ),
        ),
        formulas=(
            "p_M = 2·y_1·P/{1 + √[1 + 4·K_D·(2 − y_1)·y_1·P]}",
            "p_D = K_D·p_M²",
            "η_D = 100·2·p_D/(p_M + 2·p_D)",
            "φ_1 = p_M/(y_1·P), φ_2 = (P − p_M − p_D)/[(1 − y_1)·P]",
            "Z = P/(P + p_D)",
            "φ_s = 2/[1 + √(1 + 4·K_D·p_s)], K_1 = γ_1·p_s·φ_s/(φ_1·P)",
            "δ_K = 100·(φ_s/φ_1 − 1)",
        ),
        assumptions=(
            "Single molecules, pairs and the other components are ideal gases.",
            "Only pairs form, no larger groups, and the other components do not join them.",
        ),
        limitations=(
            "The constant K_D depends strongly on temperature and must come from a data source for the acid.",
            "For moderate pressure. Water or alcohols can also bind to the acid, which is left out.",
        ),
        sources=(THEORY,),
        related=(
            "mechanical/X-1301",
            "mechanical/X-1203",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)
