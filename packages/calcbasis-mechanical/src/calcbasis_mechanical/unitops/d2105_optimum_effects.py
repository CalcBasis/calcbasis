"""mechanical/D-2105 — number of effects with the lowest cost."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EFFECT_COST, positive

CALC_ID = "mechanical/D-2105"


def _formula(v, ctx):
    first, factor = v["first_economy"], v["economy_factor"]
    steam_price = v["steam_price"] / 1000.0  # per kg
    water = v["evaporation"] * v["operating_hours"]

    def economy(n: int) -> float:
        return first * sum(factor**i for i in range(n))

    def fixed(n: int) -> float:
        return v["single_effect_cost"] / v["payback_years"] * n ** v["cost_exponent"]

    def total(n: int) -> float:
        return fixed(n) + water * steam_price / economy(n)

    limit = int(v["most_effects"])
    best = min(range(1, limit + 1), key=total)
    if best == limit:
        ctx.warn("limit_reached", "The cost still falls at the largest number of effects that was allowed.")
    out = {
        "best_effects": best,
        "total_cost": total(best),
        "fixed_cost": fixed(best),
        "steam_cost": water * steam_price / economy(best),
        "steam_economy": economy(best),
        "steam_flow": v["evaporation"] / economy(best),
        "one_effect_more": total(best + 1) - total(best),
        "saving_against_one": total(1) - total(best),
    }
    if best > 1:
        out["one_effect_less"] = total(best - 1) - total(best)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best number of evaporator effects",
        version="1.0.0",
        summary=("Number of effects at which the yearly cost of the plant and its steam is lowest."),
        keywords=(
            "optimum number of effects",
            "evaporator economics",
            "multiple effect cost",
            "steam cost evaporator",
            "最佳效数",
            "多效蒸发经济性",
            "蒸汽费用",
            "设备折旧",
        ),
        inputs=(
            positive("evaporation", "Water evaporated in the whole plant.", "kg/h", "V"),
            positive("operating_hours", "Hours of operation in a year.", "1", "H_y", hard_max=8784.0),
            positive(
                "single_effect_cost", "Cost of a plant with one effect for this duty, in any currency.", "1", "C_1"
            ),
            positive("payback_years", "Years over which the plant is written off.", "1", "n_y"),
            positive("steam_price", "Price of 1000 kg of steam, in the same currency.", "1", "P_s"),
            positive(
                "first_economy",
                "Steam economy of a single effect, kg of water per kg of steam.",
                "1",
                "S_1",
                required=False,
                default=0.8,
                default_reason="typical of a single effect",
                hard_max=1.5,
            ),
            positive(
                "economy_factor",
                "Economy that each further effect adds, over that of the effect before.",
                "1",
                "S_2",
                hard_max=1.0,
            ),
            positive(
                "cost_exponent",
                "Exponent of the fixed cost over the number of effects.",
                "1",
                "n_C",
                required=False,
                default=0.75,
                default_reason="relation of the source",
                hard_max=2.0,
            ),
            Param(
                "most_effects",
                "Largest number of effects to look at.",
                symbol="n_m",
                hard_min=1,
                whole=True,
                required=False,
                default=10,
                default_reason="more are rare",
                hard_max=30,
            ),
        ),
        outputs=(
            Output("best_effects", "Number of effects with the lowest cost.", "1", "n_e"),
            Output("total_cost", "Fixed cost and steam in a year.", "1", "C_y"),
            Output("fixed_cost", "Fixed cost in a year.", "1", "C_f"),
            Output("steam_cost", "Cost of the steam in a year.", "1", "C_s"),
            Output("steam_economy", "Water evaporated per kg of steam.", "1", "S_e"),
            Output("steam_flow", "Live steam.", "kg/h", "D_1"),
            Output("one_effect_less", "Additional yearly cost with one effect less.", "1", "ΔC_a"),
            Output("one_effect_more", "Additional yearly cost with one effect more.", "1", "ΔC_b"),
            Output("saving_against_one", "Yearly saving over a single effect.", "1", "ΔC_1"),
        ),
        formulas=(
            "C_f(n) = C_1/n_y·n^n_C",
            "S_e(n) = S_1·(1 + S_2 + S_2² + … + S_2^(n − 1))",
            "C_s(n) = H_y·V·P_s/(1000·S_e(n))",
            "C_y = C_f + C_s, lowest at n = n_e",
            "D_1 = V/S_e, ΔC_a = C_y(n_e − 1) − C_y(n_e), ΔC_b = C_y(n_e + 1) − C_y(n_e), ΔC_1 = C_y(1) − C_y(n_e)",
        ),
        assumptions=(
            ("The fixed cost of the plant grows with a power of the number of effects."),
            ("Labour, cooling water and power do not depend on the number of effects and are left out."),
        ),
        limitations=(
            (
                "The boiling point rise limits the number of effects long before the cost does when the solution "
                "is strong; check it with mechanical/D-2101."
            ),
            ("The curve is flat near its lowest point, so one effect less is often the better choice."),
        ),
        sources=(EFFECT_COST,),
        related=(
            "mechanical/D-2106",
            "mechanical/D-2101",
            "mechanical/D-2109",
            "mechanical/D-5111",
        ),
        formula=_formula,
    )
)
