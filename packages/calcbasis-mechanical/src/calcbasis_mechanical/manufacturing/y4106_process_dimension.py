"""mechanical/Y-4106 — process dimension from a dimension chain."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CHAIN, scope_error

CALC_ID = "mechanical/Y-4106"


def _formula(v, ctx):
    if v["closing_upper"] < v["closing_lower"]:
        raise scope_error(CALC_ID, "the upper deviation is below the lower one.", "Swap the deviations.")
    size, high, low = 0.0, 0.0, 0.0
    for i, link in enumerate(v["links"], 1):
        if link["sign"] == 0:
            raise scope_error(CALC_ID, f"link {i} has no direction.", "Give 1 or −1 as its sign.")
        if link["upper"] < link["lower"]:
            raise scope_error(CALC_ID, f"the upper deviation of link {i} is below the lower one.", "Swap them.")
        size += link["sign"] * link["nominal"]
        high += link["upper"] if link["sign"] > 0 else -link["lower"]
        low += link["lower"] if link["sign"] > 0 else -link["upper"]
    top, bottom = v["closing_upper"] - high, v["closing_lower"] - low
    closing = v["closing_upper"] - v["closing_lower"]
    if top - bottom <= 1e-9 * max(1.0, closing):
        raise scope_error(
            CALC_ID,
            "the known dimensions use up the whole tolerance of the closing dimension.",
            "Tighten them, or machine from the design datum.",
        )
    nominal = v["closing_nominal"] - size
    if v["unknown_direction"] == "decreasing":
        nominal, top, bottom = -nominal, -bottom, -top
    if nominal + bottom <= 0.0:
        raise scope_error(CALC_ID, "the unknown dimension comes out negative.", "Check the signs of the links.")
    return {
        "nominal": nominal,
        "upper": top,
        "lower": bottom,
        "largest": nominal + top,
        "smallest": nominal + bottom,
        "tolerance": top - bottom,
        "tolerance_share": (top - bottom) / closing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Process dimension from a dimension chain",
        version="1.0.0",
        summary="Nominal size and limits of an unknown process dimension so that a design dimension or a machining allowance that is not measured directly stays within its limits.",
        keywords=(
            "process dimension",
            "tolerance chain",
            "datum change",
            "machining allowance",
            "工序尺寸",
            "工艺尺寸链",
            "基准不重合",
            "余量校核",
        ),
        inputs=(
            Param(
                "closing_nominal",
                "Nominal size of the dimension that results (design dimension or allowance).",
                unit="mm",
                symbol="A_0",
                hard_min=0.0,
            ),
            Param("closing_upper", "Its upper deviation.", unit="mm", symbol="ES_0"),
            Param("closing_lower", "Its lower deviation.", unit="mm", symbol="EI_0"),
            Param(
                "links",
                "Known dimensions of the chain.",
                kind="table",
                fields=(
                    Param("nominal", "Nominal size.", unit="mm", symbol="A_i", hard_min=0.0, hard_min_exclusive=True),
                    Param("upper", "Upper deviation.", unit="mm", symbol="ES_i"),
                    Param("lower", "Lower deviation.", unit="mm", symbol="EI_i"),
                    Param(
                        "sign",
                        "1 if the closing dimension grows with this one, −1 if it shrinks.",
                        symbol="s_i",
                        hard_max=1.0,
                        whole=True,
                        hard_min=-1.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "unknown_direction",
                "Whether the closing dimension grows or shrinks with the unknown one.",
                kind="choice",
                choices=("increasing", "decreasing"),
            ),
        ),
        outputs=(
            Output("nominal", "Nominal size of the process dimension.", "mm", "A_x"),
            Output("upper", "Its upper deviation.", "mm", "ES_x"),
            Output("lower", "Its lower deviation.", "mm", "EI_x"),
            Output("largest", "Largest size.", "mm", "A_1"),
            Output("smallest", "Smallest size.", "mm", "A_2"),
            Output("tolerance", "Tolerance that is left for it.", "mm", "T_x"),
            Output("tolerance_share", "Its share of the tolerance of the closing dimension.", "1", "r_T"),
        ),
        formulas=(
            "A_0 = Σ s_i·A_i + s_x·A_x",
            "ES_0 = Σ₊ ES − Σ₋ EI, EI_0 = Σ₊ EI − Σ₋ ES",
            "T_x = T_0 − Σ T_i",
        ),
        assumptions=(
            "All dimensions of the chain run in one direction.",
            "Worst case: all links may lie at their limits together.",
        ),
        limitations=(
            "The converted tolerance is smaller than the design tolerance, so a part outside it can still be good: measure the design dimension before scrapping it.",
        ),
        sources=(CHAIN,),
        related=(
            "mechanical/M-1010",
            "mechanical/M-1011",
            "mechanical/Y-4101",
        ),
        formula=_formula,
    )
)
