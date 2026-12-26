"""Shared parts of the calculations of chilled and heating water systems."""

from __future__ import annotations

import math

from calcbasis import Param

HEAT = 4186.8  # kJ/(m³·K): 1000 kg/m³ times 4.1868 kJ/(kg·K), as in G = Q/(1.163·Δt)

FLOW = Param("flow", "Water flow.", unit="m**3/h", symbol="G", hard_min=0.0, hard_min_exclusive=True)
PUMPS = Param(
    "pumps",
    "Circulating pumps that run at design load, one row for each kind.",
    kind="table",
    min_rows=1,
    max_rows=20,
    fields=(
        Param("number", "Number of these pumps that run.", symbol="n_i", hard_min=1.0, hard_max=20.0, whole=True),
        Param(
            "flow",
            "Design flow of one pump.",
            unit="m**3/h",
            symbol="G_i",
            hard_min=0.0,
            hard_min_exclusive=True,
        ),
        Param("head", "Design head of the pump.", unit="m", symbol="H_i", hard_min=0.0, hard_min_exclusive=True),
        Param(
            "efficiency",
            "Efficiency of the pump at its design point.",
            symbol="η_i",
            hard_min=0.1,
            hard_max=0.95,
        ),
    ),
)


def pump_ratio(pumps, load: float) -> float:
    """Electric power of the pumps per heat carried, with 0.88 for motor and drive."""
    return 0.003096 * sum(p["number"] * p["flow"] * p["head"] / p["efficiency"] for p in pumps) / load


def flow_factor(pumps) -> float:
    """A of table 8.5.12-2: 0.002725/0.88 over the usual efficiency of pumps of this flow."""
    largest = max(p["flow"] for p in pumps)
    return 0.004225 if largest <= 60.0 else 0.003858 if largest <= 200.0 else 0.003749


def valve_lift(share: float, characteristic: str, rangeability: float) -> float:
    """Opening of a valve that passes this share of its full flow coefficient."""
    if characteristic == "linear":
        return share
    return max(0.0, 1.0 + math.log(share) / math.log(rangeability))


def valve_share(lift: float, characteristic: str, rangeability: float) -> float:
    """Share of the full flow coefficient at this opening."""
    return lift if characteristic == "linear" else rangeability ** (lift - 1.0)


CHARACTERISTIC = Param(
    "characteristic",
    "How the flow coefficient grows with the opening of the valve.",
    kind="choice",
    choices=("equal_percentage", "linear"),
    default="equal_percentage",
    default_reason="advised by clause 9.2.5 of GB 50736 for water",
)
RANGEABILITY = Param(
    "rangeability",
    "Ratio of the largest to the smallest flow coefficient that the valve controls.",
    symbol="R_v",
    hard_min=5.0,
    hard_max=500.0,
    default=30.0,
    default_reason="usual value of control valves",
)
