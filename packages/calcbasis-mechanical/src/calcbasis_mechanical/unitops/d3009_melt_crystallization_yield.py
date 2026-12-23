"""mechanical/D-3009 — yield of melt crystallization with a eutectic."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error, share

CALC_ID = "mechanical/D-3009"


def _formula(v, ctx):
    feed, eutectic = v["feed_fraction"], v["eutectic_fraction"]
    liquor = eutectic if v["liquor_fraction"] is None else v["liquor_fraction"]
    if feed <= eutectic:
        raise scope_error(
            CALC_ID,
            "the feed lies on the other side of the eutectic, so the other component crystallizes.",
            "Purify it by another method first, or calculate for the other component.",
        )
    if not eutectic <= liquor < feed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquor must lie between the eutectic and the feed.",
            hint="Read liquor_fraction from the melting curve at the final temperature.",
        )
    mass = v["feed_mass"]
    crystals = mass * (feed - liquor) / (1.0 - liquor)
    rest = mass - crystals
    kept = v["liquor_retention"] * crystals
    if kept > rest:
        raise scope_error(CALC_ID, "the crystals would hold more liquor than there is.", "Lower liquor_retention.")
    product = crystals + kept
    pure = crystals + kept * liquor
    greatest = (feed - eutectic) / ((1.0 - eutectic) * feed)
    return {
        "crystal_mass": crystals,
        "crystal_yield": crystals / (mass * feed),
        "greatest_yield": greatest,
        "product_mass": product,
        "product_purity": pure / product,
        "product_yield": pure / (mass * feed),
        "liquor_mass": rest - kept,
        "solid_share": crystals / mass,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Yield and purity of melt crystallization",
        version="1.0.0",
        summary=(
            "Crystals that a melt of two components gives when it is cooled towards the eutectic, by the lever "
            "rule, the greatest yield possible, and the purity of a product that keeps some of the liquor."
        ),
        keywords=(
            "melt crystallization",
            "eutectic yield",
            "lever rule",
            "fractional crystallization",
            "freeze concentration",
            "熔融结晶",
            "共晶点",
            "低共熔",
            "杠杆规则",
            "冷冻浓缩",
        ),
        inputs=(
            positive("feed_mass", "Melt at the start.", "kg", "F"),
            share(
                "feed_fraction",
                "Mass fraction of the component that crystallizes, in the feed.",
                "x_F",
                hard_min_exclusive=True,
            ),
            share("eutectic_fraction", "Mass fraction of the same component at the eutectic point.", "x_E"),
            share(
                "liquor_fraction",
                "Mass fraction of the same component in the liquor at the final temperature, from the melting curve. The eutectic value if left out.",
                "x_L",
                required=False,
            ),
            Param(
                "liquor_retention",
                "Liquor left on the crystals, kg per kg of crystals.",
                unit="1",
                symbol="k_r",
                required=False,
                default=0.0,
                default_reason="crystals free of liquor",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("crystal_mass", "Pure crystals.", "kg", "C"),
            Output("crystal_yield", "Share of the component that crystallizes.", "1", "y"),
            Output("greatest_yield", "Yield if the melt is cooled to the eutectic point.", "1", "y_E"),
            Output("product_mass", "Crystals with the liquor on them.", "kg", "m_p"),
            Output("product_purity", "Mass fraction of the component in the product.", "1", "x_p"),
            Output("product_yield", "Share of the component in the product.", "1", "y_p"),
            Output("liquor_mass", "Liquor drained off.", "kg", "L"),
            Output("solid_share", "Mass share of crystals before the liquor is drained.", "1", "y_c"),
        ),
        formulas=(
            "C = F·(x_F − x_L)/(1 − x_L), x_L ≥ x_E",
            "y = C/(F·x_F), y_E = (x_F − x_E)/[(1 − x_E)·x_F]",
            "m_p = C·(1 + k_r), L = F − m_p",
            "x_p = (1 + k_r·x_L)/(1 + k_r), y_p = m_p·x_p/(F·x_F)",
            "y_c = C/F",
        ),
        assumptions=(
            ("The two components mix fully as a melt and form no mixed crystals."),
            ("The liquor is in balance with the crystals at the end."),
        ),
        limitations=(
            ("Fast growth traps liquor inside the crystals, which draining and sweating remove only in part."),
            ("A slurry with more than about half solids no longer flows; layers on a cold wall can go further."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3008",
        ),
        formula=_formula,
    )
)
