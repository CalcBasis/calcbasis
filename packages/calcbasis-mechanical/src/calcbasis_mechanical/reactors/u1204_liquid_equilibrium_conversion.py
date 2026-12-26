"""mechanical/U-1204 — equilibrium conversion in a liquid."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import nonnegative, own, positive
from ._equilibrium import Equilibrium

CALC_ID = "mechanical/U-1204"


def _formula(v, ctx):
    if v["species"][0]["coefficient"] >= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: row 1 must be the key reactant with a negative coefficient.",
            hint="Used species are negative, formed species positive.",
        )
    rows = v["species"]
    nu, start = [r["coefficient"] for r in rows], [r["concentration"] for r in rows]
    if start[0] <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there is no key reactant.", hint="Put another reactant first.")
    balance = Equilibrium(CALC_ID, nu, start, 1.0, False)
    extent = balance.extent(math.log(v["equilibrium_constant"]))
    conversion = -nu[0] * extent / start[0]
    out = {"conversion": conversion, "extent": extent}
    quotient = balance.log_quotient(0.0)
    if abs(quotient) < 690.0:
        out["quotient_feed"] = math.exp(quotient)
    for i, n in enumerate(balance.amounts(extent), 1):
        out[f"out_{i}"] = n
    if conversion < -1e-9:
        ctx.warn("runs_backwards", "The mixture lies beyond the equilibrium: the reaction runs backwards.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium conversion of a reaction in a liquid",
        version="1.0.0",
        summary=(
            "Conversion and concentrations at equilibrium of one reaction in a liquid of constant volume, for any "
            "coefficients and any start composition, for example an esterification."
        ),
        keywords=(
            "equilibrium conversion liquid",
            "esterification equilibrium",
            "law of mass action",
            "equilibrium concentrations",
            "Kc",
            "液相平衡转化率",
            "酯化反应平衡",
            "质量作用定律",
            "平衡浓度",
        ),
        inputs=(
            Param(
                "species",
                "Species of the equation, the key reactant first. Leave out a solvent whose concentration does not change.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    Param(
                        "coefficient",
                        "Moles in the equation: negative if used, positive if formed.",
                        unit="1",
                        symbol="ν_i",
                        hard_min=-50.0,
                        hard_max=50.0,
                    ),
                    nonnegative("concentration", "Concentration at the start.", "mol/L", "C_i0"),
                ),
            ),
            positive("equilibrium_constant", "Equilibrium constant with concentrations in mol/L.", "1", "K_c"),
        ),
        outputs=(
            Output("conversion", "Conversion of the key reactant at equilibrium.", "1", "X_e"),
            Output("extent", "Extent of reaction per volume.", "mol/L", "ξ_e"),
            Output("quotient_feed", "Reaction quotient at the start, if all products are there.", "1", "Q_0"),
            Output("out_1", "Concentration of species 1 at equilibrium.", "mol/L", "C_1"),
            Output("out_2", "Concentration of species 2 at equilibrium.", "mol/L", "C_2"),
            Output("out_3", "Concentration of species 3 at equilibrium.", "mol/L", "C_3"),
            Output("out_4", "Concentration of species 4 at equilibrium.", "mol/L", "C_4"),
            Output("out_5", "Concentration of species 5 at equilibrium.", "mol/L", "C_5"),
            Output("out_6", "Concentration of species 6 at equilibrium.", "mol/L", "C_6"),
            Output("out_7", "Concentration of species 7 at equilibrium.", "mol/L", "C_7"),
            Output("out_8", "Concentration of species 8 at equilibrium.", "mol/L", "C_8"),
        ),
        formulas=(
            "C_i = C_i0 + ν_i·ξ_e",
            "ΠC_i^ν_i = K_c",
            "X_e = |ν_1|·ξ_e/C_10",
        ),
        assumptions=(
            ("Constant density, one reaction, activity coefficients of 1 or contained in the equilibrium constant."),
        ),
        limitations=(
            (
                "Equilibrium constants of liquids often change with the composition: use one measured in a similar "
                "mixture."
            ),
            ("If a product leaves the liquid, by distillation for example, the reaction goes further than calculated."),
        ),
        sources=(
            own(
                "Law of mass action",
                "The mole balance of one reaction put into the equilibrium constant and solved for the extent; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1203",
            "mechanical/U-1202",
            "mechanical/U-2004",
            "mechanical/U-2005",
        ),
        formula=_formula,
    )
)
