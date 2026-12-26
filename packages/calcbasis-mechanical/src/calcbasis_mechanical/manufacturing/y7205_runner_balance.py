"""mechanical/Y-7205 — balance of two runner branches."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import POWER_LAW, round_area

CALC_ID = "mechanical/Y-7205"


def _formula(v, ctx):
    n, share = v["flow_exponent"], v["flow_ratio"]
    power = 3.0 * n + 1.0
    lengths = v["second_length"] / v["first_length"]
    diameter = v["first_diameter"] * (lengths * share**n) ** (1.0 / power)
    volume = round_area(v["first_diameter"]) * v["first_length"] + round_area(diameter) * v["second_length"]
    return {
        "second_diameter": diameter,
        "unbalanced_ratio": lengths ** (-1.0 / n),
        "rate_ratio": share * (v["first_diameter"] / diameter) ** 3,
        "runner_volume": volume / 1000.0,
        "pressure_exponent": power,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Balance of two runner branches",
        version="1.0.0",
        summary="Diameter of a runner branch that gives the same pressure drop as another branch of different length or flow, and the uneven flow if both are made alike.",
        keywords=(
            "runner balance",
            "multi-cavity mould",
            "family mould",
            "artificial balance",
            "流道平衡",
            "多腔模",
            "人工平衡",
            "家族模",
        ),
        inputs=(
            Param(
                "first_length",
                "Length of the first branch, whose diameter is known.",
                unit="mm",
                symbol="L_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_diameter",
                "Diameter of the first branch.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_length",
                "Length of the second branch.",
                unit="mm",
                symbol="L_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_ratio",
                "Flow wanted in the second branch over the first.",
                symbol="q",
                required=False,
                default=1.0,
                default_reason="equal cavities",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("flow_exponent", "Exponent n of the power law of the melt.", symbol="n", hard_max=1.5, hard_min=0.05),
        ),
        outputs=(
            Output("second_diameter", "Diameter of the second branch.", "mm", "d_2"),
            Output(
                "unbalanced_ratio",
                "Flow of the second over the first branch if both have the first diameter.",
                "1",
                "q_u",
            ),
            Output("rate_ratio", "Wall shear rate of the second over the first branch when balanced.", "1", "g_r"),
            Output("runner_volume", "Volume of both branches when balanced.", "cm**3", "V_b"),
            Output("pressure_exponent", "Power of the diameter in the pressure drop.", "1", "m_d"),
        ),
        formulas=(
            "Δp ~ L·Qⁿ/d^m_d, m_d = 3·n + 1",
            "d_2 = d_1·(L_2/L_1·qⁿ)^(1/m_d)",
            "q_u = (L_1/L_2)^(1/n)",
        ),
        assumptions=(
            "Round runners, one melt temperature and no frozen layer.",
            "The cavities need the same pressure.",
        ),
        limitations=(
            "Thin branches heat the melt by shear and thick ones cool it less; trials decide.",
            "Such a balance holds for one material and one speed; equal lengths balance for all.",
            "Gates can be balanced in the same way but react more strongly.",
        ),
        sources=(POWER_LAW,),
        related=(
            "mechanical/Y-7204",
            "mechanical/Y-7203",
        ),
        formula=_formula,
    )
)
