"""mechanical/D-3008 — purity and yield of repeated recrystallization."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error

CALC_ID = "mechanical/D-3008"


def _formula(v, ctx):
    product = v["solid_mass"] * (1.0 - v["impurity_share"])
    impurity = v["solid_mass"] * v["impurity_share"]
    first_product, first_impurity = product, impurity
    hot, cold, kept, per_solid = (
        v[n] for n in ("hot_solubility", "cold_solubility", "liquor_retention", "solvent_ratio")
    )
    if cold >= hot:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solubility must be lower in the cold than in the heat.",
            hint="Check the two solubilities.",
        )
    used = 0.0
    for step in range(1, int(v["steps"]) + 1):
        solvent = per_solid * (product + impurity)
        if product > hot * solvent * (1.0 + 1e-9):
            raise scope_error(CALC_ID, f"in step {step} the solvent does not dissolve the solid.", "Use more solvent.")
        crystals = product - cold * solvent
        if crystals <= 0.0:
            raise scope_error(
                CALC_ID, f"in step {step} everything stays dissolved.", "Use less solvent or cool deeper."
            )
        limit = v["impurity_solubility"]
        if limit is not None and impurity > limit * solvent:
            raise scope_error(
                CALC_ID, f"in step {step} the impurity crystallizes too.", "Use more solvent or another solvent."
            )
        carried = min(kept * crystals / solvent, 1.0)
        product, impurity = crystals + carried * cold * solvent, impurity * carried
        used += solvent
    return {
        "purity": product / (product + impurity),
        "impurity_left": 1e6 * impurity / (product + impurity),
        "yield": product / first_product,
        "product_mass": product + impurity,
        "impurity_removed": 1.0 - impurity / first_impurity if first_impurity > 0.0 else 0.0,
        "solvent_total": used,
        "solvent_per_product": used / (product + impurity),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Recrystallization: purity and yield",
        version="1.0.0",
        summary=(
            "Purity and yield when a solid is dissolved hot and crystallized cold one or more times, with the "
            "impurity that stays in the mother liquor and comes back with the liquor on the crystals."
        ),
        keywords=(
            "recrystallization",
            "purification by crystallization",
            "purity of crystals",
            "fractional crystallization",
            "mother liquor on crystals",
            "重结晶",
            "分步结晶",
            "结晶纯度",
            "结晶收率",
            "杂质去除",
        ),
        inputs=(
            positive("solid_mass", "Impure solid at the start.", "kg", "m_0"),
            Param(
                "impurity_share",
                "Impurity in it, by mass. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="z_0",
                hard_min=0.0,
                hard_max=0.9999,
            ),
            positive("solvent_ratio", "Fresh solvent per kg of solid in each step.", "1", "R_s"),
            positive(
                "hot_solubility",
                "Solubility of the product at the dissolving temperature, per kg of solvent.",
                "1",
                "s_1",
            ),
            Param(
                "cold_solubility",
                "Solubility of the product at the final temperature, per kg of solvent.",
                unit="1",
                symbol="s_2",
                hard_min=0.0,
            ),
            Param(
                "liquor_retention",
                "Solvent that stays on the crystals after filtering, per kg of crystals. It dries on them with all it holds.",
                unit="1",
                symbol="k_r",
                hard_min=0.0,
            ),
            positive(
                "impurity_solubility",
                "Solubility of the impurity at the final temperature, per kg of solvent, to check that it stays dissolved.",
                "1",
                "s_i",
                required=False,
            ),
            Param(
                "steps",
                "Number of crystallizations.",
                unit="1",
                symbol="n",
                required=False,
                default=1,
                default_reason="crystallized once",
                whole=True,
                hard_min=1,
                hard_max=20,
            ),
        ),
        outputs=(
            Output("purity", "Purity of the dry product.", "1", "x_p"),
            Output("impurity_left", "Impurity in the product, mg per kg.", "1", "x_i"),
            Output("yield", "Share of the product recovered.", "1", "y"),
            Output("product_mass", "Dry product.", "kg", "m_p"),
            Output("impurity_removed", "Share of the impurity removed.", "1", "y_i"),
            Output("solvent_total", "Solvent for all steps.", "kg", "S_t"),
            Output("solvent_per_product", "Solvent per kg of product.", "1", "R_p"),
        ),
        formulas=(
            "S = R_s·(m_A + m_I), m_A ≤ s_1·S",
            "C = m_A − s_2·S",
            "f = min(k_r·C/S, 1)",
            "m_A' = C + f·s_2·S, m_I' = f·m_I, repeated n times",
            "x_p = m_A/(m_A + m_I), x_i = 10⁶·(1 − x_p)",
            "y = m_A/[m_0·(1 − z_0)], m_p = m_A + m_I",
            "y_i = 1 − m_I/(m_0·z_0), S_t = Σ S, R_p = S_t/m_p",
        ),
        assumptions=(
            (
                "The impurity stays dissolved and does not enter the crystals. The mother liquor of each step is "
                "not used again."
            ),
            ("The impurity does not change the solubility of the product."),
        ),
        limitations=(
            ("Impurities that form mixed crystals or are enclosed in the crystals are not removed this way."),
            ("Washing the crystals improves the purity: see mechanical/D-3308."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3308",
            "mechanical/D-3010",
        ),
        formula=_formula,
    )
)
