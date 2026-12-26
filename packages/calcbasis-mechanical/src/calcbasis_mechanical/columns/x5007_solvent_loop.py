"""mechanical/X-5007 — absorber and stripper joined by a solvent loop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5007"


LOOP = own(
    "Balances and stages of an absorber and a stripper in a loop",
    "Derived from the balances of the solute and the Kremser relation for straight equilibrium lines.",
)


def stages(calc_id, ratio, factor):
    """Ideal stages for a ratio of the distances from equilibrium at inlet and outlet."""
    if abs(factor - 1.0) < 1e-7:
        return ratio - 1.0
    inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
    if inner <= 0.0:
        raise scope_error(
            calc_id, "no number of stages reaches the outlet with this factor below 1.", "Take a factor above 1."
        )
    return math.log(inner) / math.log(factor)


def _formula(v, ctx):
    gas, rich, clean, lean = v["gas_flow"], v["gas_inlet"], v["gas_outlet"], v["lean_content"]
    slope, hot = v["absorber_slope"], v["stripper_slope"]
    if clean >= rich:
        raise value_error(CALC_ID, "the gas must lose solute.", "gas_outlet lies below gas_inlet.")
    if slope * lean >= clean:
        raise scope_error(
            CALC_ID,
            f"the solvent holds too much solute; the lean content must be below {clean / slope:.4g}.",
            "Strip further, or use more solvent-friendly conditions in the absorber.",
        )
    if lean <= 0.0:
        raise scope_error(CALC_ID, "a stripper cannot remove the last trace.", "Give a lean content above 0.")
    moved = gas * (rich - clean)
    solvent = v["absorption_factor"] * slope * gas
    loaded = lean + moved / solvent
    steam = v["stripping_factor"] * solvent / hot
    if hot <= slope:
        ctx.warn("no_swing", "The equilibrium in the stripper is no better than in the absorber: it needs much gas.")
    return {
        "solvent_flow": solvent,
        "minimum_solvent": moved / (rich / slope - lean),
        "rich_content": loaded,
        "absorber_stages": stages(CALC_ID, (rich - slope * lean) / (clean - slope * lean), v["absorption_factor"]),
        "stripping_gas": steam,
        "minimum_stripping_gas": moved / (hot * loaded),
        "stripper_stages": stages(CALC_ID, loaded / lean, v["stripping_factor"]),
        "stripper_outlet": moved / steam,
        "solute_flow": moved,
        "highest_lean": clean / slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solvent loop of absorber and stripper: circulation, stripping gas and stages",
        version="1.0.0",
        summary=(
            "Circulation of a solvent between an absorber and a stripper, the stripping gas, the ideal stages of "
            "both columns and the solute content at every point, for a gas that has to be cleaned to a given "
            "level."
        ),
        keywords=(
            "absorber stripper loop",
            "solvent circulation rate",
            "lean solvent loading",
            "rich solvent loading",
            "absorption with regeneration",
            "stripping gas demand",
            "吸收解吸联合",
            "溶剂循环量",
            "贫液",
            "富液",
            "吸收剂再生",
            "解吸气用量",
            "吸收塔解吸塔回路",
        ),
        inputs=(
            positive("gas_flow", "Molar flow of the gas without the solute.", "kmol/h", "G"),
            positive("gas_inlet", "Mole ratio of the solute in the gas at the inlet.", "1", "Y_1"),
            positive("gas_outlet", "Mole ratio of the solute wanted at the outlet.", "1", "Y_2"),
            positive("absorber_slope", "Slope of the equilibrium line Y = m·X in the absorber.", "1", "m_A"),
            positive(
                "stripper_slope",
                "Slope of the equilibrium line in the stripper, which is hotter or at a lower pressure.",
                "1",
                "m_S",
            ),
            Param(
                "lean_content",
                "Mole ratio of the solute in the solvent that enters the absorber.",
                symbol="X_2",
                hard_min=0.0,
            ),
            positive(
                "absorption_factor",
                "Absorption factor L/(m_A·G).",
                "1",
                "A",
                default=1.5,
                default_reason="a starting value; compare several",
            ),
            positive(
                "stripping_factor",
                "Stripping factor m_S·G_S/L.",
                "1",
                "S",
                default=1.5,
                default_reason="a starting value; compare several",
            ),
        ),
        outputs=(
            Output("solvent_flow", "Molar flow of the solvent without solute.", "kmol/h", "L"),
            Output("minimum_solvent", "Least flow of solvent, with endless stages.", "kmol/h", "L_min"),
            Output("rich_content", "Mole ratio of the solute in the solvent that leaves the absorber.", "1", "X_1"),
            Output("absorber_stages", "Ideal stages of the absorber.", "1", "N_A"),
            Output("stripping_gas", "Molar flow of the stripping gas or steam.", "kmol/h", "G_S"),
            Output("minimum_stripping_gas", "Least flow of it, with endless stages.", "kmol/h", "G_m"),
            Output("stripper_stages", "Ideal stages of the stripper.", "1", "N_S"),
            Output("stripper_outlet", "Mole ratio of the solute in the gas that leaves the stripper.", "1", "Y_S"),
            Output("solute_flow", "Solute that is moved.", "kmol/h", "n_A"),
            Output("highest_lean", "Highest lean content with which the outlet can be reached at all.", "1", "X_m"),
        ),
        formulas=(
            "L = A·m_A·G, L_min = G·(Y_1 − Y_2)/(Y_1/m_A − X_2)",
            "X_1 = X_2 + G·(Y_1 − Y_2)/L, n_A = G·(Y_1 − Y_2), X_m = Y_2/m_A",
            "N_A = ln[(Y_1 − m_A·X_2)/(Y_2 − m_A·X_2)·(1 − 1/A) + 1/A]/ln A",
            "G_S = S·L/m_S, G_m = L·(X_1 − X_2)/(m_S·X_1), Y_S = n_A/G_S",
            "N_S = ln[X_1/X_2·(1 − 1/S) + 1/S]/ln S",
            "for a factor of 1: N = (Y_1 − Y_2)/(Y_2 − m_A·X_2) or (X_1 − X_2)/X_2",
        ),
        assumptions=(
            (
                "Straight equilibrium lines in mole ratios, each column at one temperature; the solvent does not "
                "evaporate."
            ),
            "The stripping gas enters without solute.",
        ),
        limitations=(
            "Heat of absorption warms the solvent and raises m_A: check with the outlet temperature.",
            ("Chemical solvents such as amines have curved equilibrium lines; use loadings as in mechanical/X-6001."),
            (
                "A lean content near X_m needs very many stages in the absorber, a very low one many in the stripper: "
                "the best value lies between."
            ),
        ),
        sources=(LOOP,),
        related=(
            "mechanical/S-4108",
            "mechanical/S-4107",
            "mechanical/X-6001",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)
