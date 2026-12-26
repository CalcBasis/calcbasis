"""mechanical/U-2005 — net rate and approach to equilibrium."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    GAS_CONSTANT,
    LECTURE_REVERSIBLE,
    ZERO,
    exp_or_zero,
    nonnegative,
    positive,
    scope_error,
    temperature,
)

CALC_ID = "mechanical/U-2005"


def _formula(v, ctx):
    log = -math.log(v["equilibrium_constant"])
    log -= v["coefficient_a"] * math.log(v["concentration_a"])
    if v["concentration_b"] is not None:
        log -= v["coefficient_b"] * math.log(v["concentration_b"])
    zero = v["concentration_c"] == 0.0 or v["concentration_d"] == 0.0
    if not zero:
        log += v["coefficient_c"] * math.log(v["concentration_c"])
        if v["concentration_d"] is not None:
            log += v["coefficient_d"] * math.log(v["concentration_d"])
        if log > 600.0:
            raise scope_error(CALC_ID, "the mixture is far beyond equilibrium.", "Check the units and coefficients.")
    beta = 0.0 if zero else exp_or_zero(log)
    out = {
        "net_rate": v["forward_rate"] * (1.0 - beta),
        "reverse_rate": v["forward_rate"] * beta,
        "reaction_quotient": beta * v["equilibrium_constant"],
        "approach": beta,
    }
    if v["temperature"] is not None and not zero:
        out["gibbs_change"] = GAS_CONSTANT * (v["temperature"] + ZERO) * log / 1000.0
    if beta > 1.0:
        ctx.warn("runs_backwards", "The mixture is beyond equilibrium: the reaction runs backwards.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Net rate of a reversible reaction and approach to equilibrium",
        version="1.0.0",
        summary=(
            "Net rate of a reversible reaction with up to two reactants and two products from the forward rate, "
            "the concentrations and the equilibrium constant, with the approach to equilibrium and the driving "
            "force."
        ),
        keywords=(
            "reversible reaction net rate",
            "approach to equilibrium",
            "reaction quotient",
            "equilibrium constant Kc",
            "driving force of a reaction",
            "reverse reaction rate",
            "可逆反应净速率",
            "反应商",
            "接近平衡程度",
            "平衡常数",
            "逆反应速率",
        ),
        inputs=(
            positive("forward_rate", "Rate of the forward reaction at these concentrations.", "mol/(L*min)", "r_f"),
            positive(
                "equilibrium_constant",
                "Equilibrium constant K_c with concentrations in mol/L, for the reaction as written with these coefficients.",
                "1",
                "K_c",
            ),
            positive("concentration_a", "Concentration of reactant A.", "mol/L", "C_A"),
            nonnegative("concentration_c", "Concentration of product C.", "mol/L", "C_C"),
            positive(
                "concentration_b", "Concentration of reactant B, if there is one.", "mol/L", "C_B", required=False
            ),
            nonnegative(
                "concentration_d", "Concentration of product D, if there is one.", "mol/L", "C_D", required=False
            ),
            positive(
                "coefficient_a", "Coefficient of A.", "1", "a", required=False, default=1.0, default_reason="one mole"
            ),
            positive(
                "coefficient_b", "Coefficient of B.", "1", "b", required=False, default=1.0, default_reason="one mole"
            ),
            positive(
                "coefficient_c", "Coefficient of C.", "1", "c", required=False, default=1.0, default_reason="one mole"
            ),
            positive(
                "coefficient_d", "Coefficient of D.", "1", "d", required=False, default=1.0, default_reason="one mole"
            ),
            temperature("temperature", "Temperature, for the driving force in energy.", "t", required=False),
        ),
        outputs=(
            Output("net_rate", "Net rate; negative if the reaction runs backwards.", "mol/(L*min)", "r"),
            Output("reverse_rate", "Rate of the reverse reaction.", "mol/(L*min)", "r_r"),
            Output("reaction_quotient", "Reaction quotient with concentrations in mol/L.", "1", "Q"),
            Output("approach", "Approach to equilibrium: 1 at equilibrium, above 1 beyond it.", "1", "β"),
            Output("gibbs_change", "Gibbs energy of reaction at these concentrations.", "kJ/mol", "Δ G"),
        ),
        formulas=(
            "Q = C_C^c·C_D^d/(C_A^a·C_B^b)",
            "β = Q/K_c",
            "r_r = β·r_f, r = r_f·(1 − β)",
            "ΔG = R·T·ln β",
        ),
        assumptions=(
            "The rate law agrees with the equilibrium: the reverse rate follows from the forward rate and K_c.",
            "Ideal mixture.",
        ),
        limitations=(
            "K_c has to belong to the reaction with the same coefficients; doubling the equation squares K_c.",
            ("If the slowest step runs several times per turn of the reaction, the factor 1 − β takes another power."),
        ),
        sources=(LECTURE_REVERSIBLE,),
        related=(
            "mechanical/U-2001",
            "mechanical/U-3001",
            "mechanical/U-1003",
        ),
        formula=_formula,
    )
)
