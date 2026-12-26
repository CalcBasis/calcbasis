"""mechanical/U-1002 — limiting reactant and excess."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOLE_BALANCE, fraction, missing, nonnegative, positive

CALC_ID = "mechanical/U-1002"


def _formula(v, ctx):
    amounts, need = [], []
    for i, row in enumerate(v["reactants"], 1):
        if (row["amount"] > 0.0) == (row["mass"] > 0.0):
            raise CalcError(
                "missing_input" if row["amount"] == 0.0 else "invalid_value",
                f"{CALC_ID}: reactant {i} needs either its amount or its mass.",
                hint="Give one of them above zero.",
            )
        if row["mass"] > 0.0 and row["molar_mass"] == 0.0:
            raise missing(CALC_ID, f"reactant {i} has a mass but no molar mass.", "Give molar_mass.")
        amounts.append(row["amount"] or 1000.0 * row["mass"] / row["molar_mass"])
        need.append(row["coefficient"])
    extents = [n / c for n, c in zip(amounts, need, strict=True)]
    most = min(extents)
    extent = v["conversion"] * most
    out = {"limiting_reactant": extents.index(most) + 1, "extent_max": most, "extent": extent}
    for i, (n, c, x) in enumerate(zip(amounts, need, extents, strict=True), 1):
        out[f"excess_{i}"] = x / most - 1.0
        out[f"left_{i}"] = max(n - c * extent, 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limiting reactant and excess of the others",
        version="1.0.0",
        summary=(
            "Finds the reactant that runs out first in a mixture of up to six reactants, given in moles or in "
            "masses, with the largest possible extent of reaction and the excess of every other reactant."
        ),
        keywords=(
            "limiting reactant",
            "limiting reagent",
            "excess reactant",
            "stoichiometric ratio",
            "percent excess",
            "extent of reaction maximum",
            "限制反应物",
            "过量系数",
            "过量百分数",
            "化学计量比",
            "关键组分",
        ),
        inputs=(
            Param(
                "reactants",
                "Reactants, each with its coefficient in the equation and its amount in moles, or its mass and molar mass.",
                kind="table",
                min_rows=1,
                max_rows=6,
                fields=(
                    positive("coefficient", "Moles in the equation of the reaction.", "1", "ν_i"),
                    nonnegative(
                        "amount",
                        "Amount fed; 0 if the mass is given.",
                        "mol",
                        "n_i",
                        default=0.0,
                        default_reason="given by mass",
                    ),
                    nonnegative(
                        "mass",
                        "Mass fed, if the amount is not given.",
                        "kg",
                        "m_i",
                        default=0.0,
                        default_reason="given by amount",
                    ),
                    nonnegative(
                        "molar_mass",
                        "Molar mass, with the mass.",
                        "g/mol",
                        "M_i",
                        default=0.0,
                        default_reason="given by amount",
                    ),
                ),
            ),
            fraction(
                "conversion",
                "Conversion of the limiting reactant, for the amounts left.",
                "X",
                required=False,
                default=1.0,
                default_reason="reaction to the end",
            ),
        ),
        outputs=(
            Output("limiting_reactant", "Row of the reactant that runs out first.", "1", "i_L"),
            Output("extent_max", "Extent of reaction when it is used up.", "mol", "ξ_m"),
            Output("extent", "Extent at the given conversion.", "mol", "ξ"),
            Output("excess_1", "Excess of reactant 1 over the need: 0.1 is 10 %.", "1", "e_1"),
            Output("excess_2", "Excess of reactant 2 over the need: 0.1 is 10 %.", "1", "e_2"),
            Output("excess_3", "Excess of reactant 3 over the need: 0.1 is 10 %.", "1", "e_3"),
            Output("excess_4", "Excess of reactant 4 over the need: 0.1 is 10 %.", "1", "e_4"),
            Output("excess_5", "Excess of reactant 5 over the need: 0.1 is 10 %.", "1", "e_5"),
            Output("excess_6", "Excess of reactant 6 over the need: 0.1 is 10 %.", "1", "e_6"),
            Output("left_1", "Reactant 1 left.", "mol", "n_r1"),
            Output("left_2", "Reactant 2 left.", "mol", "n_r2"),
            Output("left_3", "Reactant 3 left.", "mol", "n_r3"),
            Output("left_4", "Reactant 4 left.", "mol", "n_r4"),
            Output("left_5", "Reactant 5 left.", "mol", "n_r5"),
            Output("left_6", "Reactant 6 left.", "mol", "n_r6"),
        ),
        formulas=(
            "n_i = m_i/M_i, if masses are given",
            "ξ_m = min(n_i/ν_i), ξ = X·ξ_m",
            "e_i = n_i/(ν_i·ξ_m) − 1",
            "n_ri = n_i − ν_i·ξ",
        ),
        assumptions=("One reaction. The equation of the reaction is balanced.",),
        limitations=(
            "If two reactants run out together, the first row is named.",
            "Several reactions at once are in mechanical/U-1004.",
        ),
        sources=(MOLE_BALANCE,),
        related=(
            "mechanical/U-1001",
            "mechanical/U-1003",
            "mechanical/U-1004",
        ),
        formula=_formula,
    )
)
