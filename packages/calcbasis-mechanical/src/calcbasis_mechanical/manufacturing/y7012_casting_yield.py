"""mechanical/Y-7012 — casting yield, melt and charge mix."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MASS_BALANCE, many, scope_error

CALC_ID = "mechanical/Y-7012"


def _formula(v, ctx):
    casting = v["castings_per_mold"] * v["casting_mass"]
    mold = casting + v["riser_mass"] + v["gating_mass"]
    need_molds = v["good_castings"] / (v["castings_per_mold"] * (1.0 - v["scrap"] / 100.0))
    molds = many(CALC_ID, need_molds, "moulds")
    kept = 1.0 - v["melt_loss"] / 100.0
    melt = molds * mold / (1.0 - v["spill"] / 100.0)
    charge = melt / kept
    good = v["good_castings"] * v["casting_mass"]
    content = price = 0.0
    if v["charge"]:
        total = sum(row["share"] for row in v["charge"])
        if abs(total - 100.0) > 0.01:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the shares of the charge add up to {total:g} %, not 100 %.",
                hint="Correct the shares.",
            )
        content = sum(row["share"] * row["content"] * row["recovery"] for row in v["charge"]) / 1e4 / kept
        price = sum(row["share"] * row["price"] for row in v["charge"]) / 100.0
        if content > 100.0:
            raise scope_error(CALC_ID, "the melt would hold more than 100 % of the element.", "Check the contents.")
    return {
        "mold_mass": mold,
        "casting_yield": 100.0 * casting / mold,
        "molds": molds,
        "melt_mass": melt,
        "charge_mass": charge,
        "returns": molds * mold - good,
        "overall_yield": 100.0 * good / charge,
        "melt_content": content,
        "charge_price": price,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Casting yield, melt and charge mix",
        version="1.0.0",
        summary="Yield of a mould, metal to melt for a number of good castings with losses and scrap, and the content of one element and the price of a charge mix.",
        keywords=(
            "casting yield",
            "charge calculation",
            "melt loss",
            "returns",
            "出品率",
            "工艺出品率",
            "炉料配比",
            "熔炼量",
            "配料",
        ),
        inputs=(
            Param(
                "casting_mass", "Mass of one casting.", unit="kg", symbol="m_c", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("castings_per_mold", "Castings in one mould.", symbol="n", hard_min=1.0, whole=True),
            Param("riser_mass", "Mass of risers of one mould.", unit="kg", symbol="m_r", hard_min=0.0),
            Param(
                "gating_mass", "Mass of sprue, runners and gates of one mould.", unit="kg", symbol="m_g", hard_min=0.0
            ),
            Param("good_castings", "Number of good castings wanted.", symbol="N", hard_min=1.0, whole=True),
            Param(
                "scrap",
                "Share of castings that are scrapped.",
                unit="percent",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="no scrap",
                hard_min=0.0,
                hard_max=95.0,
            ),
            Param(
                "spill",
                "Share of the melt that is spilled or left over.",
                unit="percent",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="no spill",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "melt_loss",
                "Loss of mass while melting.",
                unit="percent",
                symbol="l",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "charge",
                "Materials of the charge. The shares must add up to 100 %.",
                kind="table",
                fields=(
                    Param("share", "Share of the charge.", unit="percent", symbol="x_i", hard_min=0.0, hard_max=100.0),
                    Param(
                        "content",
                        "Content of the element in the material.",
                        unit="percent",
                        symbol="c_i",
                        hard_min=0.0,
                        hard_max=100.0,
                    ),
                    Param(
                        "recovery",
                        "Share of the element that stays in the melt.",
                        unit="percent",
                        symbol="y_i",
                        required=False,
                        default=100.0,
                        default_reason="nothing burns off",
                        hard_min=0.0,
                        hard_max=150.0,
                    ),
                    Param(
                        "price",
                        "Price of one kilogram.",
                        symbol="p_i",
                        required=False,
                        default=0.0,
                        default_reason="not asked",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
        ),
        outputs=(
            Output("mold_mass", "Metal in one mould.", "kg", "m_m"),
            Output("casting_yield", "Castings over metal poured.", "percent", "Y_c"),
            Output("molds", "Moulds to pour.", "1", "n_m"),
            Output("melt_mass", "Liquid metal needed.", "kg", "m_s"),
            Output("charge_mass", "Mass to charge.", "kg", "m_e"),
            Output("returns", "Risers, gates and scrap that go back to the furnace.", "kg", "m_b"),
            Output("overall_yield", "Good castings over charge.", "percent", "Y_t"),
            Output("melt_content", "Content of the element in the melt; zero without a charge table.", "percent", "c"),
            Output("charge_price", "Price of one kilogram of charge; zero without a charge table.", "1", "p"),
        ),
        formulas=(
            "m_m = n·m_c + m_r + m_g, Y_c = n·m_c/m_m",
            "n_m = ⌈N/(n·(1 − a))⌉",
            "m_s = n_m·m_m/(1 − q), m_e = m_s/(1 − l)",
            "c = Σ x_i·c_i·y_i/(1 − l), p = Σ x_i·p_i",
        ),
        assumptions=(
            "Scrap is found after pouring, so its metal goes back to the furnace.",
            "The melt loss does not take away the element that is followed; its own loss is in the recovery.",
        ),
        limitations=(
            "One element at a time; run the calculation again for the next one.",
            "Castings beyond the number wanted, from full moulds, are counted as returns.",
        ),
        sources=(MASS_BALANCE,),
        related=(
            "mechanical/Y-7005",
            "mechanical/Y-7003",
        ),
        formula=_formula,
    )
)
