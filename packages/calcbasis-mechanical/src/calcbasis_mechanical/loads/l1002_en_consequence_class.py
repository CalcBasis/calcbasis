"""mechanical/L-1002 — consequences classes, reliability index and K_FI, EN 1990 Annex B."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1002"

# class -> (β for 1 year, β for 50 years, K_FI)
CLASSES = {"CC1": (4.2, 3.3, 0.9), "CC2": (4.7, 3.8, 1.0), "CC3": (5.2, 4.3, 1.1)}


def _formula(v, ctx):
    one, fifty, factor = CLASSES[v["consequences_class"]]
    out = {
        "action_multiplier": factor,
        "reliability_index_50_years": fifty,
        "reliability_index_1_year": one,
        "failure_probability_50_years": 0.5 * math.erfc(fifty / math.sqrt(2.0)),
        "failure_probability_1_year": 0.5 * math.erfc(one / math.sqrt(2.0)),
    }
    if v["partial_factor"] is not None:
        out["adjusted_partial_factor"] = factor * v["partial_factor"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Consequences class and factor K_FI (EN 1990 Annex B)",
        version="1.0.0",
        summary="Factor K_FI on the partial factors of unfavourable actions, and the minimum reliability index with its failure probability, for consequences classes CC1 to CC3 by EN 1990 Annex B.",
        keywords=(
            "EN 1990",
            "consequences class",
            "CC2",
            "reliability class",
            "KFI",
            "reliability index",
            "partial factor",
            "后果等级",
            "可靠度等级",
            "可靠指标",
            "欧标结构重要性系数",
        ),
        inputs=(
            Param(
                "consequences_class",
                "CC1: low consequence of failure, farm buildings that people do not normally enter, greenhouses; CC2: medium, homes and offices; CC3: high, grandstands, concert halls.",
                kind="choice",
                choices=tuple(CLASSES),
            ),
            Param(
                "partial_factor",
                "Partial factor of an unfavourable action, for example 1.35 or 1.5.",
                symbol="γ_F",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("action_multiplier", "Factor on the partial factors of unfavourable actions.", "1", "K_FI"),
            Output("adjusted_partial_factor", "Partial factor times K_FI.", "1", "K_FI γ_F"),
            Output("reliability_index_50_years", "Minimum reliability index, 50 years.", "1", "β_50"),
            Output("reliability_index_1_year", "Minimum reliability index, 1 year.", "1", "β_1"),
            Output("failure_probability_50_years", "Failure probability that belongs to β_50.", "1", "P_f,50"),
            Output("failure_probability_1_year", "Failure probability that belongs to β_1.", "1", "P_f,1"),
        ),
        formulas=(
            "K_FI = 0.9, 1.0, 1.1 for CC1, CC2, CC3",
            "β_50 = 3.3, 3.8, 4.3; β_1 = 4.2, 4.7, 5.2",
            "P_f = Φ(−β)",
        ),
        assumptions=("Reliability classes RC1 to RC3 go with consequences classes CC1 to CC3.",),
        limitations=(
            "K_FI is for fundamental combinations and only for unfavourable actions.",
            "For class 3 the standard prefers stricter supervision and inspection to the factor.",
            "The annex is informative; the National Annex says whether it is used.",
        ),
        sources=(
            Source(
                title="EN 1990:2002+A1:2005, Eurocode — Basis of structural design",
                publisher="CEN",
                license_status="method_cited",
                section="Annex B, B3.1 to B3.3, Tables B1 to B3",
                note="Read from a public PDF copy; a National Annex may set other values.",
            ),
        ),
        related=(
            "mechanical/L-7002",
            "mechanical/L-9107",
        ),
        formula=_formula,
    )
)
