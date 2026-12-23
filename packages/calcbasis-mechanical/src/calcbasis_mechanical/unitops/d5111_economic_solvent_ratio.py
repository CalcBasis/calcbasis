"""mechanical/D-5111 — solvent flow with the lowest cost of an extraction."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SOLVENT_COST, bisect, positive, scope_error

CALC_ID = "mechanical/D-5111"


def _sums(factor: float, stages: int) -> tuple[float, float]:
    """1 + E + ... + E^N and its derivative."""
    total, slope = 1.0, 0.0
    for _ in range(stages):
        slope = slope * factor + total
        total = total * factor + 1.0
    return total, slope


def _formula(v, ctx):
    n = int(v["stages"])
    price = 1.0 / (v["distribution"] * v["value_ratio"] * v["feed_ratio"])  # solvent cost per unit of E
    if price >= 1.0:
        raise scope_error(
            CALC_ID,
            "the solvent costs more than the solute it takes up is worth.",
            "Look for a solvent with a greater distribution ratio or a cheaper recovery.",
        )

    def slope(e: float) -> float:
        total, rise = _sums(e, n)
        return price - rise / total / total

    high = min(1.0 / price, 1e5)
    best = bisect(slope, 0.0, high)
    left = 1.0 / _sums(best, n)[0]
    flow, feed = best * v["carrier_flow"] / v["distribution"], v["carrier_flow"] * v["feed_ratio"]
    if best < 1.0:
        ctx.warn("low_factor", "The best extraction factor is below 1: more stages do not raise the recovery much.")
    return {
        "best_solvent_flow": flow,
        "extraction_factor": best,
        "extracted_share": 1.0 - left,
        "solute_lost": feed * left,
        "raffinate": v["feed_ratio"] * left,
        "extract": feed * (1.0 - left) / flow,
        "cost_share": price * best + left,
        "solvent_cost_share": price * best / (price * best + left),
        "solvent_ratio": flow / v["carrier_flow"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Most economic solvent flow of an extraction",
        version="1.0.0",
        summary=(
            "Solvent flow at which the cost of handling the solvent and the value of the solute lost with the "
            "raffinate add up to the least, for a given number of ideal stages in counterflow."
        ),
        keywords=(
            "economic solvent ratio",
            "optimum solvent rate",
            "extraction cost optimization",
            "solvent to feed ratio",
            "solute loss",
            "经济溶剂比",
            "最佳溶剂用量",
            "萃取成本",
            "溶剂比优化",
            "相比优化",
        ),
        inputs=(
            positive("carrier_flow", "Carrier liquid without the solute.", "kg/h", "F_c"),
            positive("feed_ratio", "Solute in the feed, kg per kg of carrier.", "1", "X_F"),
            positive("distribution", "Distribution ratio, kg per kg of solvent over kg per kg of carrier.", "1", "K"),
            Param("stages", "Ideal stages.", unit="1", symbol="N", whole=True, hard_min=1, hard_max=50),
            positive(
                "value_ratio", "Value of 1 kg of solute over the cost to recover and pump 1 kg of solvent.", "1", "R_v"
            ),
        ),
        outputs=(
            Output("best_solvent_flow", "Solvent flow with the lowest cost.", "kg/h", "S"),
            Output("extraction_factor", "Extraction factor there.", "1", "E_f"),
            Output("extracted_share", "Share of the solute extracted.", "1", "y_e"),
            Output("solute_lost", "Solute lost with the raffinate.", "kg/h", "m_l"),
            Output("raffinate", "Solute in the raffinate, kg per kg of carrier.", "1", "X_R"),
            Output("extract", "Solute in the extract, kg per kg of solvent.", "1", "Y_E"),
            Output("cost_share", "Cost of solvent and loss over the value of the solute fed.", "1", "z_c"),
            Output("solvent_cost_share", "Share of the solvent in this cost.", "1", "z_S"),
            Output("solvent_ratio", "Solvent over carrier.", "1", "R_S"),
        ),
        formulas=(
            "X_R/X_F = 1/(1 + E_f + E_f² + … + E_f^N), E_f = K·S/F_c",
            "z_c = E_f/(K·R_v·X_F) + X_R/X_F",
            "E_f from dz_c/dE_f = 0",
            "S = E_f·F_c/K, R_S = S/F_c",
            "y_e = 1 − X_R/X_F, m_l = F_c·X_R, Y_E = F_c·(X_F − X_R)/S",
            "z_S = E_f/(K·R_v·X_F·z_c)",
        ),
        assumptions=(
            ("Fresh solvent holds no solute, the distribution ratio is constant and every stage is ideal."),
            ("The cost of the solvent grows in proportion to its flow. The plant itself is not counted."),
        ),
        limitations=(
            ("Flooding and the smallest phase ratio of the equipment can rule out the cheapest flow."),
            ("The cost of 1 kg of solvent is that of its distillation, its pumping and its loss, not its price."),
        ),
        sources=(SOLVENT_COST,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5110",
            "mechanical/D-5102",
        ),
        formula=_formula,
    )
)
