"""Inputs that the calculations of tank foundations share."""

from __future__ import annotations

from calcbasis import Param

CONCRETE = Param(
    "concrete_density",
    "Density of the reinforced concrete.",
    unit="kg/m**3",
    symbol="ρ_c",
    default=2400.0,
    default_reason="usual value for reinforced concrete",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=5000.0,
)
SOIL = Param(
    "soil_density",
    "Density of the compacted fill.",
    unit="kg/m**3",
    symbol="ρ_s",
    default=1900.0,
    default_reason="usual value for compacted granular fill",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=3000.0,
)
LIQUID = Param(
    "specific_gravity",
    "Specific gravity of the liquid.",
    symbol="G",
    default=1.0,
    default_reason="water, for the water test",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=3.0,
)
