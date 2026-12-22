"""Shared inputs of the wire rope calculations (M-64xx)."""

from __future__ import annotations

from calcbasis import Param

from ._drive import positive

ROPE_DIAMETER = positive("rope_diameter", "Diameter of the rope.", "mm", "d")


def efficiency(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="percent",
        symbol=symbol,
        hard_min=50.0,
        hard_max=100.0,
        range_reason="a sheave that turns loses a few percent",
    )
