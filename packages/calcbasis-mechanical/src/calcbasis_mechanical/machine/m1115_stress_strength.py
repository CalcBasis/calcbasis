"""mechanical/M-1115 — reliability from the overlap of stress and strength."""

from __future__ import annotations

import math
from statistics import NormalDist

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-1115"
OVERLAP = Source(
    title="Interference of a stress and a strength distribution",
    license_status="own_derivation",
    note="A part fails if its strength is below its stress. The difference of two independent normal values is normal "
    "again; for lognormal values the same holds for the logarithm of their ratio.",
)


def _index(kind: str, strength: float, strength_dev: float, stress: float, stress_dev: float) -> float:
    if kind == "normal":
        return (strength - stress) / math.hypot(strength_dev, stress_dev)
    a, b = 1.0 + (strength_dev / strength) ** 2, 1.0 + (stress_dev / stress) ** 2
    return math.log(strength / stress * math.sqrt(b / a)) / math.sqrt(math.log(a * b))


def _formula(v, ctx):
    kind = v["distribution"]
    strength, stress = v["strength_mean"], v["stress_mean"]
    dev, dev_s = v["strength_deviation"], v["stress_deviation"]
    if dev == 0.0 and dev_s == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: neither the stress nor the strength scatters.",
            hint="Give strength_deviation or stress_deviation above zero; without scatter use the safety factor.",
        )
    bell = NormalDist()
    index = _index(kind, strength, dev, stress, dev_s)
    out = {
        "reliability_index": index,
        "failure_probability": bell.cdf(-index) * 100.0,
        "reliability": bell.cdf(index) * 100.0,
        "central_safety_factor": strength / stress,
    }
    target = v["required_reliability"]
    if target is not None:
        z = bell.inv_cdf(target / 100.0)
        part, part_s = dev / strength, dev_s / stress
        if kind == "normal":
            # (n − 1)² = z²·((n·part)² + part_s²) for the ratio n of the means, with the sign of z.
            a, c = 1.0 - (z * part) ** 2, 1.0 - (z * part_s) ** 2
            if a <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: a strength with {100 * part:.3g} % scatter cannot reach this reliability.",
                    hint="With this scatter a normal distribution always leaves weaker parts. Reduce the scatter or use "
                    "the lognormal distribution.",
                )
            root = math.sqrt(max(1.0 - a * c, 0.0))
            needed = (1.0 + math.copysign(root, z)) / a
        else:
            log_a, log_b = math.log(1.0 + part**2), math.log(1.0 + part_s**2)
            needed = math.exp(z * math.sqrt(log_a + log_b) + (log_a - log_b) / 2.0)
        out["target_index"] = z
        out["required_safety_factor"] = needed
        out["required_strength"] = needed * stress
        if index < z * (1.0 - 1e-9) if z > 0.0 else index < z - 1e-9:
            ctx.warn("reliability_too_low", "The reliability is below the one asked for.")
    if index < 0.0:
        ctx.warn("mean_strength_below_stress", "The mean strength is below the mean stress; most parts fail.")
    return out


def _spread(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Reliability from stress and strength scatter",
        version="1.0.0",
        summary="Probability that the strength of a part is above its stress when both scatter, for normal or lognormal values, "
        "and the mean strength for a wanted reliability.",
        keywords=(
            "stress strength interference",
            "reliability index",
            "failure probability",
            "probabilistic design",
            "应力强度干涉",
            "可靠度计算",
            "失效概率",
            "可靠性设计",
        ),
        inputs=(
            positive("strength_mean", "Mean strength of the part.", "MPa", "S"),
            _spread("strength_deviation", "Standard deviation of the strength.", "s_S"),
            positive("stress_mean", "Mean stress.", "MPa", "σ_m"),
            _spread("stress_deviation", "Standard deviation of the stress.", "s_σ"),
            Param(
                "distribution",
                "Distribution of both values.",
                kind="choice",
                choices=("normal", "lognormal"),
                default="normal",
                default_reason="the usual first assumption",
            ),
            Param(
                "required_reliability",
                "Wanted reliability.",
                unit="percent",
                symbol="R_req",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.9999999,
                range_reason="a reliability of 100 % cannot be reached",
            ),
        ),
        outputs=(
            Output("reliability", "Probability that the part holds.", "percent", "R"),
            Output("failure_probability", "Probability that the part fails.", "percent", "P_f"),
            Output("reliability_index", "Distance of the means in standard deviations.", "1", "β"),
            Output("central_safety_factor", "Mean strength over mean stress.", "1", "n_c"),
            Output("target_index", "Reliability index for the wanted reliability.", "1", "β_req"),
            Output(
                "required_safety_factor",
                "Ratio of the means for the wanted reliability, same relative scatter.",
                "1",
                "n_req",
            ),
            Output("required_strength", "Mean strength for the wanted reliability.", "MPa", "S_req"),
        ),
        formulas=(
            "normal: β = (S − σ_m)/√(s_S² + s_σ²)",
            "lognormal: β = ln((S/σ_m)·√(b/a))/√(ln(a·b))",
            "a = 1 + (s_S/S)², b = 1 + (s_σ/σ_m)²",
            "R = Φ(β), P_f = 1 − R, n_c = S/σ_m",
            "S_req = n_req·σ_m with β(n_req) = β_req = Φ⁻¹(R_req)",
        ),
        assumptions=(
            "Stress and strength are independent of each other.",
            "The strength does not change with time; for fatigue use the strength at the wanted life.",
        ),
        limitations=(
            "Very small probabilities depend on the far ends of the distributions, which tests seldom cover.",
            "Both values follow the same kind of distribution. Other distributions are not covered.",
        ),
        sources=(OVERLAP,),
        related=("mechanical/M-1013", "mechanical/M-1303"),
        formula=_formula,
    )
)
