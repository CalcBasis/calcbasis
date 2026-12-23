"""mechanical/D-3010 — purge of mother liquor for a limit of an impurity."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error

CALC_ID = "mechanical/D-3010"


def _formula(v, ctx):
    salt, limit, s, keep = v["salt_feed"], v["impurity_limit"], v["solubility"], v["liquor_retention"]
    impurity = salt * v["impurity_in_feed"]
    crystals = salt - s * impurity / limit
    purge = impurity / limit - keep * crystals
    level = limit
    if crystals <= 0.0:
        raise scope_error(
            CALC_ID,
            "the purge would carry all the salt away.",
            "Allow more impurity in the liquor, or clean the feed first.",
        )
    if purge < 0.0:  # the liquor on the crystals carries the impurity away
        ctx.warn("no_purge", "The liquor on the crystals already carries the impurity away: no purge is needed.")
        purge = 0.0
        crystals = salt / (1.0 + keep * s)
        level = impurity / (keep * crystals)
    product = crystals * (1.0 + keep * (s + level))
    return {
        "purge_water": purge,
        "purge_solution": purge * (1.0 + s + level),
        "salt_lost": purge * s,
        "crystals": crystals,
        "salt_recovery": 1.0 - purge * s / salt,
        "impurity_in_liquor": level,
        "product_impurity": crystals * keep * level / product,
        "enrichment": level / (v["impurity_in_feed"] / v["feed_water"]) if v["feed_water"] and impurity > 0.0 else None,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mother liquor purge for an impurity limit",
        version="1.0.0",
        summary=(
            "Mother liquor that must leave a crystallization with recycle so that a soluble impurity stays below "
            "its limit, with the salt lost, the yield and the impurity that the liquor on the crystals leaves in "
            "the product."
        ),
        keywords=(
            "mother liquor purge",
            "bleed",
            "impurity build-up",
            "crystallization recycle",
            "purge rate",
            "product purity",
            "母液排放",
            "母液循环",
            "杂质累积",
            "排母液量",
            "结晶纯度",
        ),
        inputs=(
            positive("salt_feed", "Salt that enters with the feed.", "kg/h", "m_F"),
            Param(
                "impurity_in_feed",
                "Impurity in the feed, kg per kg of salt.",
                unit="1",
                symbol="z_F",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "impurity_limit", "Highest allowed impurity in the mother liquor, kg per kg of water.", "1", "c_m"
            ),
            Param(
                "solubility",
                "Solubility of the salt in this liquor, kg per kg of water.",
                unit="1",
                symbol="s",
                hard_min=0.0,
            ),
            Param(
                "liquor_retention",
                "Water of the mother liquor that stays on the crystals after the centrifuge and washing, kg per kg of crystals.",
                unit="1",
                symbol="k_r",
                required=False,
                default=0.0,
                default_reason="crystals washed clean",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive(
                "feed_water", "Water in the feed, kg per kg of salt, for the enrichment.", "1", "w_F", required=False
            ),
        ),
        outputs=(
            Output("purge_solution", "Mother liquor to purge.", "kg/h", "P"),
            Output("purge_water", "Water in the purge.", "kg/h", "P_w"),
            Output("salt_lost", "Salt lost with the purge.", "kg/h", "m_l"),
            Output("crystals", "Crystals, without the liquor on them.", "kg/h", "C"),
            Output("salt_recovery", "Share of the salt that ends up in the product.", "1", "y"),
            Output("impurity_in_liquor", "Impurity in the mother liquor, kg per kg of water.", "1", "c_L"),
            Output("product_impurity", "Impurity in the dried product, as a mass fraction.", "1", "x_i"),
            Output("enrichment", "Impurity in the liquor over that in the feed solution.", "1", "E_i"),
        ),
        formulas=(
            "m_i = m_F·z_F",
            "C = m_F − s·m_i/c_m",
            "P_w = m_i/c_m − k_r·C, c_L = c_m",
            "if P_w < 0: P_w = 0, C = m_F/(1 + k_r·s), c_L = m_i/(k_r·C)",
            "P = P_w·(1 + s + c_L), m_l = P_w·s, y = 1 − m_l/m_F",
            "x_i = k_r·c_L/[1 + k_r·(s + c_L)]",
            "E_i = c_L·w_F/z_F",
        ),
        assumptions=(
            ("The impurity stays dissolved and is not built into the crystals."),
            ("All liquor is returned except the purge and the liquor on the crystals; that liquor dries on them."),
        ),
        limitations=(
            (
                "Many impurities change the solubility and the shape of the crystals long before they reach their "
                "own solubility."
            ),
            ("Real crystals also enclose liquor, which no washing removes."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3003",
        ),
        formula=_formula,
    )
)
