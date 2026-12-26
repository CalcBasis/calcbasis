"""mechanical/U-1001 — conversion, yield and selectivity."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import MOLE_BALANCE, fraction, nonnegative, one_of, positive

CALC_ID = "mechanical/U-1001"


def _formula(v, ctx):
    fed = v["reactant_in"]
    if one_of(CALC_ID, v, ("reactant_out", "conversion")) == "conversion":
        x = v["conversion"]
    else:
        if v["reactant_out"] > fed:
            raise CalcError("invalid_value", f"{CALC_ID}: more A leaves than enters.", hint="Check the amounts.")
        x = (fed - v["reactant_out"]) / fed
    reacted, ratio = x * fed, v["product_coefficient"] / v["reactant_coefficient"]
    out = {"conversion_result": x, "converted": reacted}
    known = one_of(CALC_ID, v, ("product_out", "yield_share", "selectivity"), required=False)
    if known is None:
        return out
    if known == "product_out":
        if v["product_out"] < v["product_in"]:
            raise CalcError("invalid_value", f"{CALC_ID}: less P leaves than enters.", hint="Check the amounts.")
        formed = v["product_out"] - v["product_in"]
    elif known == "yield_share":
        formed = v["yield_share"] * fed * ratio
    else:
        formed = v["selectivity"] * reacted * ratio
    y = formed / (ratio * fed)
    if y > x * (1.0 + 1e-6) + 1e-12:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the yield {y:.4g} is larger than the conversion {x:.4g}.",
            hint="Check the analysis and the coefficients of the reaction.",
        )
    out |= {"yield_result": y, "product_formed": formed, "product_total": formed + v["product_in"]}
    if reacted > 0.0:
        out["selectivity_result"] = y / x
        if v["byproduct_out"] is not None:
            side = v["byproduct_out"] / (v["byproduct_yield"] * reacted)
            out["byproduct_selectivity"] = side
            out["unaccounted"] = 1.0 - y / x - side
            if out["unaccounted"] < -0.02:
                ctx.warn("balance_not_closed", "P and U together hold more A than was converted. Check the analysis.")
            if v["byproduct_out"] > 0.0:
                out["product_ratio"] = formed / v["byproduct_out"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion, yield and selectivity of a reactor",
        version="1.0.0",
        summary=(
            "Conversion of the key reactant, yield and selectivity of the product from amounts in and out, or any "
            "missing one of them from the others. Also the share of the reactant that is not accounted for."
        ),
        keywords=(
            "conversion yield selectivity",
            "reactor mass balance",
            "fractional conversion",
            "reaction yield",
            "selectivity from yield",
            "key reactant",
            "转化率",
            "收率",
            "选择性",
            "反应物料衡算",
            "单程转化率",
        ),
        inputs=(
            positive("reactant_in", "Key reactant A fed. Amounts can also be read as flows per hour.", "mol", "n_A0"),
            nonnegative(
                "reactant_out", "Key reactant A left. Give this or the conversion.", "mol", "n_A", required=False
            ),
            fraction("conversion", "Conversion of A.", "X_g", required=False),
            nonnegative(
                "product_out",
                "Product P at the outlet. Give this, the yield or the selectivity.",
                "mol",
                "n_P",
                required=False,
            ),
            fraction("yield_share", "Yield of P on A fed.", "Y_g", required=False),
            fraction("selectivity", "Selectivity to P on A converted.", "S_g", required=False),
            nonnegative(
                "product_in",
                "Product P already in the feed.",
                "mol",
                "n_P0",
                required=False,
                default=0.0,
                default_reason="feed without product",
            ),
            positive(
                "reactant_coefficient",
                "Moles of A in the equation of the reaction to P.",
                "1",
                "a",
                required=False,
                default=1.0,
                default_reason="one mole of A",
            ),
            positive(
                "product_coefficient",
                "Moles of P in the equation of the reaction.",
                "1",
                "p",
                required=False,
                default=1.0,
                default_reason="one mole of P",
            ),
            nonnegative("byproduct_out", "By-product U formed.", "mol", "n_U", required=False),
            positive(
                "byproduct_yield",
                "Moles of U that one mole of A gives.",
                "1",
                "u",
                required=False,
                default=1.0,
                default_reason="one to one",
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("yield_result", "Yield: A that became P over A fed.", "1", "Y"),
            Output("selectivity_result", "Selectivity: A that became P over A converted.", "1", "S"),
            Output("converted", "A converted.", "mol", "n_r"),
            Output("product_formed", "P formed.", "mol", "n_f"),
            Output("product_total", "P at the outlet.", "mol", "n_t"),
            Output("byproduct_selectivity", "A that became U over A converted.", "1", "S_U"),
            Output("unaccounted", "A converted that is found neither in P nor in U, over A converted.", "1", "x_u"),
            Output("product_ratio", "P formed over U formed, by moles.", "1", "R_P"),
        ),
        formulas=(
            "X = (n_A0 − n_A)/n_A0, n_r = X·n_A0",
            "n_f = n_t − n_P0, Y = a·n_f/(p·n_A0)",
            "S = a·n_f/(p·n_r), Y = X·S",
            "S_U = n_U/(u·n_r), x_u = 1 − S − S_U, R_P = n_f/n_U",
        ),
        assumptions=("Steady state, or a whole batch. The three terms are counted in moles of the key reactant.",),
        limitations=(
            (
                "Some authors call P per mole of A converted the yield, and P per mole of U the selectivity. Check "
                "the definition before figures are compared; the ratio of P to U is given as well."
            ),
            ("With several raw materials take the one that is used up first as key reactant, see mechanical/U-1002."),
        ),
        sources=(MOLE_BALANCE,),
        related=(
            "mechanical/U-1002",
            "mechanical/U-1006",
            "mechanical/U-1007",
        ),
        formula=_formula,
    )
)
