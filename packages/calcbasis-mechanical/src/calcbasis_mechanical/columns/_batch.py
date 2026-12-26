"""Batch column of ideal stages for two components with a constant relative volatility."""

from __future__ import annotations

from collections.abc import Callable

from calcbasis import Param

from ._common import own, positive

BATCH = own(
    "Balance of a batch column",
    "Derived from the balance of the still over a small amount distilled, dW·x_D = d(W·x_W), and the operating line "
    "stepped down stage by stage. The integrals are taken numerically with Gauss points.",
)

# places and weights of Gauss for the range from 0 to 1
POINTS = (
    (0.019855071751231912, 0.05061426814518853),
    (0.10166676129318664, 0.11119051722668721),
    (0.2372337950418355, 0.15685332293894344),
    (0.4082826787521751, 0.18134189168918083),
    (0.5917173212478248, 0.18134189168918083),
    (0.7627662049581645, 0.15685332293894344),
    (0.8983332387068134, 0.11119051722668721),
    (0.9801449282487681, 0.05061426814518853),
)


VOLATILITY = Param(
    "relative_volatility",
    "Relative volatility of the light to the heavy component.",
    symbol="α",
    hard_min=1.0,
    hard_min_exclusive=True,
    hard_max=1000.0,
)
STAGES = positive("stages", "Ideal stages, with the still as one of them.", "1", "N", whole=True, hard_max=500.0)
CHARGE = positive("charge", "Liquid in the still at the start.", "kmol", "W_0", required=False)
BOILUP = positive("boilup", "Vapour that rises from the still.", "kmol/h", "V_b", required=False)


def integral(f: Callable[[float], float], low: float, high: float) -> float:
    panels = 24 + int(abs(high - low))
    step = (high - low) / panels
    return step * sum(w * f(low + step * (i + p)) for i in range(panels) for p, w in POINTS)


def still(a: float, stages: int, share: float, top: float, d_share: float, d_top: float) -> tuple[float, float]:
    """Heavy component in the still, with its change along a parameter.

    share is R/(R + 1), top the heavy component of the distillate; d_share and d_top are their changes with the
    parameter. The heavy component keeps its accuracy when the distillate is almost pure.
    """
    y, dy = top, d_top
    for left in range(stages, 0, -1):
        below = 1.0 + (a - 1.0) * y
        x, dx = a * y / below, dy * a / below**2
        if left > 1:
            y = share * x + (1.0 - share) * top
            dy = d_share * (x - top) + share * dx + (1.0 - share) * d_top
    return x, dx


def per_charge(v, distilled: float, vapor: float) -> dict[str, float]:
    """Amounts and time from the shares of the charge."""
    out = {}
    if v["charge"] is not None:
        out["distillate"], out["residue"] = distilled * v["charge"], (1.0 - distilled) * v["charge"]
        out["vapor"] = vapor * v["charge"]
        if v["boilup"] is not None:
            out["time"] = out["vapor"] / v["boilup"]
    return out
