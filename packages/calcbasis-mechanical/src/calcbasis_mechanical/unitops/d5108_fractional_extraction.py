"""mechanical/D-5108 — separation of two solutes with two solvents."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TWO_SOLVENTS, positive, scope_error

CALC_ID = "mechanical/D-5108"


def share_to_extract(factor: float, stages: int, feed: int) -> float:
    """Share of a solute fed to one stage that leaves with the extract at stage 1."""
    if abs(factor - 1.0) < 1e-9:
        return (stages + 1 - feed) / (stages + 1)
    if factor > 1.0:
        return (1.0 - factor ** (feed - stages - 1)) / (1.0 - factor ** (-stages - 1))
    return factor**feed * (1.0 - factor ** (stages + 1 - feed)) / (1.0 - factor ** (stages + 1))


def _formula(v, ctx):
    n, f = int(v["stages"]), int(v["feed_stage"])
    if f > n:
        raise scope_error(CALC_ID, "the feed stage lies beyond the last stage.", "Give feed_stage from 1 to stages.")
    a, b = v["distribution_a"], v["distribution_b"]
    if a <= b:
        raise scope_error(CALC_ID, "solute A must go into the solvent more readily than B.", "Exchange A and B.")
    ratio = v["solvent_flow"] / v["scrub_flow"]
    to_extract_a = share_to_extract(a * ratio, n, f)
    to_extract_b = share_to_extract(b * ratio, n, f)
    fa, fb = v["feed_a"], v["feed_b"]
    extract = fa * to_extract_a + fb * to_extract_b
    raffinate = fa * (1.0 - to_extract_a) + fb * (1.0 - to_extract_b)
    if extract <= 0.0 or raffinate <= 0.0:
        raise scope_error(CALC_ID, "everything leaves with one phase.", "Change the ratio of the solvents.")
    best = 1.0 / math.sqrt(a * b)
    if not a * ratio > 1.0 > b * ratio:
        ctx.warn("poor_ratio", "Both solutes move the same way: bring the solvent ratio nearer to best_solvent_ratio.")
    return {
        "recovery_a": to_extract_a,
        "recovery_b": 1.0 - to_extract_b,
        "purity_a": fa * to_extract_a / extract,
        "purity_b": fb * (1.0 - to_extract_b) / raffinate,
        "extraction_factor_a": a * ratio,
        "extraction_factor_b": b * ratio,
        "best_solvent_ratio": best,
        "best_solvent_flow": best * v["scrub_flow"],
        "separation_factor": a / b,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Separation of two solutes with two solvents",
        version="1.0.0",
        summary=(
            "Recovery and purity of two solutes that are fed to the middle of a cascade and parted by a solvent "
            "and a scrub liquid in counterflow, with the ratio of the liquids that treats both alike."
        ),
        keywords=(
            "fractional extraction",
            "dual solvent extraction",
            "scrubbing section",
            "center fed extraction",
            "separation of two solutes",
            "分馏萃取",
            "双溶剂萃取",
            "洗涤段",
            "中间进料萃取",
            "萃取分离纯度",
        ),
        inputs=(
            positive("feed_a", "Solute A in the feed, the one that prefers the solvent.", "kg/h", "m_A"),
            positive("feed_b", "Solute B in the feed.", "kg/h", "m_B"),
            positive("distribution_a", "Distribution ratio of A, solvent over scrub liquid.", "1", "K_A"),
            positive("distribution_b", "Distribution ratio of B.", "1", "K_B"),
            positive("solvent_flow", "Solvent, in the units of the distribution ratio.", "kg/h", "S"),
            positive("scrub_flow", "Scrub liquid.", "kg/h", "W"),
            Param("stages", "Ideal stages in all.", unit="1", symbol="N", whole=True, hard_min=1, hard_max=200),
            Param(
                "feed_stage",
                "Stage of the feed, counted from the end where the extract leaves.",
                unit="1",
                symbol="f",
                whole=True,
                hard_min=1,
                hard_max=200,
            ),
        ),
        outputs=(
            Output("recovery_a", "Share of A in the extract.", "1", "y_A"),
            Output("recovery_b", "Share of B in the raffinate.", "1", "y_B"),
            Output("purity_a", "A over both solutes in the extract.", "1", "x_A"),
            Output("purity_b", "B over both solutes in the raffinate.", "1", "x_B"),
            Output("extraction_factor_a", "Extraction factor of A.", "1", "E_A"),
            Output("extraction_factor_b", "Extraction factor of B.", "1", "E_B"),
            Output("best_solvent_ratio", "Solvent over scrub liquid that treats both solutes alike.", "1", "R_b"),
            Output("best_solvent_flow", "Solvent for this ratio.", "kg/h", "S_b"),
            Output("separation_factor", "Separation factor.", "1", "β"),
        ),
        formulas=(
            "E_A = K_A·S/W, E_B = K_B·S/W",
            "y(E) = (E^(N+1) − E^f)/(E^(N+1) − 1); for E = 1: y = (N + 1 − f)/(N + 1)",
            "y_A = y(E_A), y_B = 1 − y(E_B)",
            "x_A = m_A·y_A/[m_A·y_A + m_B·(1 − y_B)], x_B = m_B·y_B/[m_B·y_B + m_A·(1 − y_A)]",
            "R_b = 1/(K_A·K_B)^0.5, S_b = R_b·W",
            "β = K_A/K_B",
        ),
        assumptions=(
            ("Both distribution ratios are constant, and the solutes do not affect each other."),
            ("The feed brings little liquid, so the flows are the same on both sides of it."),
            ("Every stage reaches equilibrium."),
        ),
        limitations=(
            (
                "If the feed is a large stream, the two sections have different extraction factors and this "
                "calculation is only a first estimate."
            ),
        ),
        sources=(TWO_SOLVENTS,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5001",
            "mechanical/D-5102",
        ),
        formula=_formula,
    )
)
