"""mechanical/U-9007 — composition of a copolymer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own
from ._polymer import COPOLYMER_LECTURE

CALC_ID = "mechanical/U-9007"


def _share(f: float, a: float, b: float) -> float:
    """Mole fraction of A in the copolymer formed from monomers with the fraction f of A."""
    g = 1.0 - f
    return (a * f * f + f * g) / (a * f * f + 2.0 * f * g + b * g * g)


def _formula(v, ctx):
    f, a, b = v["feed"], v["ratio_a"], v["ratio_b"]
    out = {"share": _share(f, a, b)}
    if (1.0 - a) * (1.0 - b) > 0.0:
        out["azeotrope"] = (1.0 - b) / (2.0 - a - b)
    if a > 1.0 and b > 1.0:
        ctx.warn("blocks", "Both ratios above 1: the monomers tend to form blocks or two polymers.")
    if v["wanted_share"] is not None:
        y = v["wanted_share"] / (1.0 - v["wanted_share"])
        # r_1·x² + (1 − y)·x − r_2·y = 0 for the ratio x of the monomers.
        half = (1.0 - y) / 2.0
        root = math.hypot(half, math.sqrt(a * b * y))
        x = b * y / (half + root) if half > 0.0 else (root - half) / a
        out["feed_wanted"] = x / (1.0 + x)
    if v["conversion"] is not None:
        span = -math.log1p(-v["conversion"])
        steps = max(200, math.ceil(2.0 * span / min(a, b, 1.0)))
        h, y = span / steps, f

        def slope(z):
            z = min(max(z, 0.0), 1.0)
            return z - _share(z, a, b)

        for _ in range(steps):
            k1 = slope(y)
            k2 = slope(y + h * k1 / 2.0)
            k3 = slope(y + h * k2 / 2.0)
            k4 = slope(y + h * k3)
            y = min(max(y + h * (k1 + 2.0 * (k2 + k3) + k4) / 6.0, 0.0), 1.0)
        used = f - (1.0 - v["conversion"]) * y
        mean = used / v["conversion"]
        out |= {
            "feed_end": y,
            "share_end": _share(y, a, b),
            "share_mean": mean,
            "conversion_a": used / f,
            "conversion_b": (v["conversion"] - used) / (1.0 - f),
        }
        if abs(out["share_end"] - out["share"]) > 0.1:
            ctx.warn("drift", "The composition drifts by more than 0.1: add the faster monomer or stop earlier.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Copolymer composition, azeotrope and drift in a batch",
        version="1.0.0",
        summary=(
            "Composition of the copolymer formed from two monomers by their reactivity ratios, the azeotropic "
            "feed, the feed for a wanted copolymer, and the drift of the feed and the mean composition up to a "
            "conversion in a batch."
        ),
        keywords=(
            "copolymer composition",
            "reactivity ratio",
            "Mayo-Lewis",
            "azeotropic copolymerization",
            "composition drift",
            "copolymerization feed",
            "共聚物组成",
            "竞聚率",
            "恒比点",
            "组成漂移",
            "共聚",
            "单体配比",
        ),
        inputs=(
            Param(
                "feed",
                "Mole fraction of monomer A in the mixture of the monomers.",
                unit="1",
                symbol="f_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            Param(
                "ratio_a",
                "Reactivity ratio of monomer A: rate constant with A over that with B, for a chain that ends in A.",
                unit="1",
                symbol="r_1",
                hard_min=0.001,
                hard_max=1000.0,
            ),
            Param("ratio_b", "Reactivity ratio of monomer B.", unit="1", symbol="r_2", hard_min=0.001, hard_max=1000.0),
            Param(
                "conversion",
                "Conversion of both monomers together, in moles, for the drift in a batch.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999,
                required=False,
            ),
            Param(
                "wanted_share",
                "Wanted mole fraction of A in the copolymer, for the feed.",
                unit="1",
                symbol="F_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
        ),
        outputs=(
            Output("share", "Mole fraction of A in the copolymer formed first.", "1", "F_0"),
            Output("azeotrope", "Feed at which copolymer and feed have the same composition.", "1", "f_a"),
            Output("feed_end", "Mole fraction of A in the monomers left.", "1", "f_e"),
            Output("share_end", "Mole fraction of A in the copolymer formed last.", "1", "F_e"),
            Output("share_mean", "Mean mole fraction of A in all the copolymer.", "1", "F_m"),
            Output("conversion_a", "Conversion of A.", "1", "X_A"),
            Output("conversion_b", "Conversion of B.", "1", "X_B"),
            Output("feed_wanted", "Feed that gives the wanted copolymer.", "1", "f_w"),
        ),
        formulas=(
            "F = (r_1·f² + f·g)/(r_1·f² + 2·f·g + r_2·g²), g = 1 − f",
            "f_a = (1 − r_2)/(2 − r_1 − r_2), if both ratios are below 1 or both above 1",
            "df/dln(M/M_0) = F − f, from M/M_0 = 1 to 1 − X",
            "F_m = [f_0 − (1 − X)·f_e]/X, X_A = X·F_m/f_0",
        ),
        assumptions=(
            "Only the last unit of the chain counts for its reactivity. Chains are long.",
            "No monomer is added in the batch, and the monomers stay mixed in one phase.",
        ),
        limitations=(
            ("Reactivity ratios depend on the source, the solvent and the temperature: check the spread of the data."),
            "In emulsions the monomers divide between water and particles.",
            "To keep the composition, add the faster monomer as it is used up.",
        ),
        sources=(
            COPOLYMER_LECTURE,
            own(
                "Balance of monomer A in a batch",
                "The monomer that leaves has the composition of the copolymer at this moment; integrated in steps.",
            ),
        ),
        related=("mechanical/U-9004",),
        formula=_formula,
    )
)
