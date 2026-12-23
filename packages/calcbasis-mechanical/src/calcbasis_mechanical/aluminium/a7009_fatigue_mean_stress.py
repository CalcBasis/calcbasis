"""mechanical/A-7009 — influence of the stress ratio on the fatigue strength of aluminium (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999_fatigue import CATEGORY, EN_FATIGUE_NOTE, EPS, bad, choice, en1999_fatigue, need, outside

CALC_ID = "mechanical/A-7009"


def _stress(name, description, symbol, **extra):
    return Param(name, description, unit="MPa", symbol=symbol, **extra)


def _ratio(low, high):
    """Stress ratio; None stands for a highest stress of zero, where the ratio has no lower end."""
    if high < -EPS:
        raise outside(
            CALC_ID, "The whole cycle is in compression.", "The code gives no factor for it. Factor 1.0 is safe."
        )
    return None if high <= EPS else low / high


def _formula(v, ctx):
    low, high = v["minimum_stress"], v["maximum_stress"]
    if high <= low:
        raise bad("The highest stress must be above the lowest one.", "Tension is positive, compression negative.")
    stress = high - low
    if v["region"] == "base_metal":
        added = v["residual_stress"] or 0.0
        ratio = _ratio(low + added, high + added)
        factor = 1.6 if ratio is None or ratio <= -1.0 else 1.2 - 0.4 * ratio if ratio < 0.5 else 1.0
    elif v["region"] == "simple_joint":
        residual = need(v, "residual_stress", "A joint")
        ratio = _ratio(2.0 * residual - stress, 2.0 * residual + stress)
        factor = 1.3 if ratio is None or ratio <= -1.0 else 0.9 - 0.4 * ratio if ratio < -0.25 else 1.0
    else:
        ratio, factor = _ratio(low, high), 1.0
    out = {"stress_range": stress, "factor": factor, "raised_category": factor * v["category"]}
    if ratio is not None:
        out["stress_ratio"] = ratio
    if factor > 1.0:
        ctx.warn("residual_stress", "Count on the bonus only if you know the residual and assembly stresses.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mean stress and fatigue strength of aluminium (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Higher fatigue strength of an aluminium detail when part of the stress cycle is compression, from the "
            "stress ratio, by Eurocode 9 part 1-3."
        ),
        keywords=(
            "aluminium fatigue R ratio enhancement",
            "aluminum mean stress effect fatigue Eurocode 9",
            "stress ratio factor f(R)",
            "铝合金 疲劳 平均应力 修正",
            "EN 1999-1-3 应力比 疲劳强度",
        ),
        inputs=(
            choice(
                "region",
                "base_metal: away from joints. simple_joint: welded or bolted joint of simple parts with known "
                "residual stress. complex: near welds, or in assemblies where the residual stress is not under control.",
                "base_metal",
                "simple_joint",
                "complex",
            ),
            _stress("minimum_stress", "Lowest stress of the cycle, tension positive.", "σ_min"),
            _stress("maximum_stress", "Highest stress of the cycle, tension positive.", "σ_max"),
            _stress(
                "residual_stress",
                "Residual stress and stress from forced fit, tension positive.",
                "σ_res",
                required=False,
            ),
            CATEGORY,
        ),
        outputs=(
            Output("raised_category", "Fatigue strength at 2 million cycles with the bonus.", "MPa", "Δσ_C,R"),
            Output("factor", "Factor for the stress ratio.", "1", "f_R"),
            Output("stress_ratio", "Stress ratio that counts.", "1", "R"),
            Output("stress_range", "Stress range.", "MPa", "Δσ"),
        ),
        formulas=(
            "Δσ = σ_max − σ_min",
            "R = (σ_min + σ_res)/(σ_max + σ_res) in the base metal",
            "R = (2·σ_res − Δσ)/(2·σ_res + Δσ) at a simple joint",
            "f_R = 1.2 − 0.4·R, from 1.0 (R ≥ 0.5) to 1.6 (R ≤ −1), in the base metal",
            "f_R = 0.9 − 0.4·R, from 1.0 (R ≥ −0.25) to 1.3 (R ≤ −1), at a simple joint; f_R = 1 if complex",
            "Δσ_C,R = f_R·Δσ_C",
        ),
        assumptions=(
            "A highest stress of zero counts as a ratio below −1.",
            "Without a value, the residual stress in the base metal is zero.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            "Drawn tubes and folded or rolled profiles can hold high residual stresses. The bonus may not hold there.",
            "Not for bonded joints.",
            "The bonus for simple joints needs a measured or calculated residual stress. Guessing it is not enough.",
        ),
        sources=(en1999_fatigue("6.3 and annex G, equations (G.1) to (G.4)", "Influence of the stress ratio."),),
        related=("mechanical/A-7001", "mechanical/A-7005", "mechanical/A-7007"),
        formula=_formula,
    )
)
