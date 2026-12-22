"""Inputs shared by the pneumatic cylinder calculations."""

from __future__ import annotations

from calcbasis import Param

AIR_BORE = Param(
    "bore_diameter",
    "Bore of the cylinder, which is the piston diameter.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
)
AIR_ROD = Param(
    "rod_diameter",
    "Diameter of the piston rod; 0 for a rodless cylinder or to neglect the rod.",
    unit="mm",
    symbol="d",
    hard_min=0.0,
)
AIR_PRESSURE = Param(
    "supply_pressure",
    "Gauge pressure of the air at the cylinder.",
    unit="bar",
    symbol="p",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=10.0,
    range_reason="most compressed air networks and cylinders work at up to about 10 bar; check the unit",
)
