"""mechanical/Y-9305 — acceptance sampling plan and OC curve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_SAMPLING, bisect, scope_error

CALC_ID = "mechanical/Y-9305"


def _accept(n: int, c: int, p: float) -> float:
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    good, bad, whole = math.log1p(-p), math.log(p), math.lgamma(n + 1)
    terms = (
        math.exp(whole - math.lgamma(d + 1) - math.lgamma(n - d + 1) + d * bad + (n - d) * good) for d in range(c + 1)
    )
    return min(1.0, math.fsum(terms))


def _formula(v, ctx):
    n, c = int(v["sample_size"]), int(v["acceptance_number"])
    if c >= n:
        raise scope_error(CALC_ID, "every lot is accepted.", "The acceptance number must be below the sample size.")
    p = v["defective_share"] / 100.0
    chance = _accept(n, c, p)
    out = {
        "acceptance_chance": 100.0 * chance,
        "good_level": 100.0 * bisect(lambda q: 0.95 - _accept(n, c, q), 0.0, 1.0, 45),
        "poor_level": 100.0 * bisect(lambda q: 0.10 - _accept(n, c, q), 0.0, 1.0, 45),
    }
    if v["lot_size"] is not None:
        lot = v["lot_size"]
        if lot < n:
            raise scope_error(CALC_ID, "the sample is larger than the lot.", "Check lot_size.")
        out["outgoing_quality"] = 100.0 * chance * p * (lot - n) / lot
        out["total_inspection"] = n + (1.0 - chance) * (lot - n)
        if n > 0.1 * lot:
            ctx.warn(
                "small_lot",
                "The sample is more than a tenth of the lot: the true chance differs from the binomial one.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acceptance sampling plan and OC curve",
        version="1.0.0",
        summary="Chance that a lot is accepted by a single sampling plan, the average outgoing quality and total inspection, and the shares of defectives accepted with 95 % and 10 % chance.",
        keywords=(
            "acceptance sampling",
            "OC curve",
            "sampling plan",
            "AQL",
            "LTPD",
            "AOQ",
            "抽样检验",
            "抽样方案",
            "接收概率",
            "OC曲线",
        ),
        inputs=(
            Param("sample_size", "Pieces in the sample.", symbol="n", hard_min=1.0, whole=True, hard_max=100000.0),
            Param(
                "acceptance_number",
                "Most defectives with which the lot is accepted.",
                symbol="c",
                hard_min=0.0,
                hard_max=10000.0,
                whole=True,
            ),
            Param(
                "defective_share",
                "Share of defectives in the lots.",
                unit="percent",
                symbol="p",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "lot_size",
                "Pieces in the lot, for outgoing quality and inspection.",
                symbol="N",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("acceptance_chance", "Chance that a lot is accepted.", "percent", "P_a"),
            Output("outgoing_quality", "Mean share of defectives after rejected lots were sorted.", "percent", "AOQ"),
            Output("total_inspection", "Mean number of pieces inspected per lot.", "1", "ATI"),
            Output("good_level", "Share of defectives accepted with 95 % chance.", "percent", "p_95"),
            Output("poor_level", "Share of defectives accepted with 10 % chance.", "percent", "p_10"),
        ),
        formulas=(
            "P_a = Σ_(d=0…c) n!/(d!·(n − d)!)·p^d·(1 − p)^(n − d)",
            "AOQ = P_a·p·(N − n)/N",
            "ATI = n + (1 − P_a)·(N − n)",
        ),
        assumptions=(
            "The sample is taken at random from a lot that is large against it.",
            "For outgoing quality and total inspection, rejected lots are sorted completely and the defectives found are replaced.",
        ),
        limitations=(
            "Plans of a sampling standard with switching rules are not looked up here; give their n and c.",
            "Sampling does not make quality: a lot at the poor level still passes one time in ten.",
        ),
        sources=(NIST_SAMPLING,),
        related=(
            "mechanical/Y-9302",
            "mechanical/Y-9301",
        ),
        formula=_formula,
    )
)
