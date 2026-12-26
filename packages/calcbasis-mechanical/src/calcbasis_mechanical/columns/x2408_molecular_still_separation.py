"""mechanical/X-2408 — separation in a molecular still."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-2408"


LANGMUIR = own(
    "Free evaporation of two substances",
    "Ratio of the evaporation rates after Langmuir, each in proportion to p/√M.",
)


def _formula(v, ctx):
    plain = v["activity_ratio"] * v["light_pressure"] / v["heavy_pressure"]
    factor = plain * math.sqrt(v["heavy_mass"] / v["light_mass"])
    if factor <= 1.0:
        raise value_error(CALC_ID, "the first substance is not the one that leaves faster.", "Exchange the two.")
    x, wanted = v["feed_fraction"], v["wanted_fraction"]
    ratio = factor * x / (1.0 - x)
    out = {
        "relative_volatility": plain,
        "separation_factor": factor,
        "distillate_fraction": ratio / (1.0 + ratio),
        "evaporation_ratio": ratio,
    }
    if wanted is not None:
        if wanted <= x:
            raise value_error(CALC_ID, "the distillate must hold more than the film.", "Check the contents.")
        out["passes"] = math.log(wanted * (1.0 - x) / (x * (1.0 - wanted))) / math.log(factor)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Molecular distillation: separation factor and stages",
        version="1.0.0",
        summary=(
            "How well two substances part in a molecular or short path still, where light molecules also leave "
            "faster, and how many passes a purity takes."
        ),
        keywords=(
            "molecular distillation separation factor",
            "short path distillation stages",
            "relative volatility molecular still",
            "number of passes molecular distillation",
            "分子蒸馏 分离因子",
            "短程蒸馏 级数",
            "分子蒸馏 相对挥发度",
            "分子蒸馏 几级",
        ),
        inputs=(
            positive(
                "light_pressure", "Vapour pressure of the light substance at the temperature of the film.", "Pa", "p_1"
            ),
            positive("heavy_pressure", "Vapour pressure of the heavy substance at that temperature.", "Pa", "p_2"),
            positive("light_mass", "Molar mass of the light substance.", "g/mol", "M_1"),
            positive("heavy_mass", "Molar mass of the heavy substance.", "g/mol", "M_2"),
            positive(
                "activity_ratio",
                "Activity coefficient of the light over that of the heavy substance in the liquid.",
                "1",
                "r_γ",
                default=1.0,
                default_reason="ideal liquid",
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light substance in the liquid film.", "x"),
            inner_fraction(
                "wanted_fraction",
                "Mole fraction of the light substance wanted in the distillate.",
                "y_w",
                required=False,
            ),
        ),
        outputs=(
            Output("relative_volatility", "Ordinary relative volatility.", "1", "α"),
            Output("separation_factor", "Relative volatility in the molecular still.", "1", "α_M"),
            Output(
                "distillate_fraction",
                "Mole fraction of the light substance in the vapour of one pass, at a small share distilled.",
                "1",
                "y",
            ),
            Output("evaporation_ratio", "Light over heavy molecules that leave the film.", "1", "r_J"),
            Output("passes", "Passes for the wanted content, each with a small share distilled.", "1", "N"),
        ),
        formulas=(
            "α = r_γ·p_1/p_2",
            "α_M = α·√(M_2/M_1)",
            "r_J = α_M·x/(1 − x)",
            "y = α_M·x/[1 + (α_M − 1)·x]",
            "N = ln{y_w·(1 − x)/[x·(1 − y_w)]}/ln α_M",
        ),
        assumptions=(
            (
                "Every molecule that leaves the film reaches the condenser, so the rates follow the equation of "
                "Langmuir."
            ),
            "The surface has the content of the film: it is mixed by wipers or thin.",
        ),
        limitations=(
            "With a residual gas pressure above a few Pa, or a poorly mixed film, the factor falls towards 1.",
            "When a large share is distilled the mean content is lower: mechanical/X-2201 with α_M gives it.",
        ),
        sources=(LANGMUIR,),
        related=(
            "mechanical/X-2201",
            "mechanical/X-2407",
        ),
        formula=_formula,
    )
)
