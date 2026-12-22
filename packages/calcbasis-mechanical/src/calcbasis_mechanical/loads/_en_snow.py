"""Shared pieces for EN 1991-1-3 snow loads."""

from __future__ import annotations

from calcbasis import Source


def en1991_1_3(section: str, note: str) -> Source:
    return Source(
        title="EN 1991-1-3:2003 (incorporating corrigenda), Actions on structures — snow loads",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note + " Recommended values; a National Annex may set others. Read from a public PDF copy.",
    )


def mu1(alpha: float) -> float:
    """Table 5.2: μ1 = 0.8 for 0–30°, 0.8(60 − α)/30 for 30–60°, 0 from 60°."""
    if alpha <= 30.0:
        return 0.8
    return 0.8 * (60.0 - alpha) / 30.0 if alpha < 60.0 else 0.0


def mu2(alpha: float) -> float:
    """Table 5.2: μ2 = 0.8 + 0.8α/30 for 0–30°, 1.6 for 30–60° (not given from 60°)."""
    return 0.8 + 0.8 * alpha / 30.0 if alpha <= 30.0 else 1.6


EXPOSURE = {"windswept": 0.8, "normal": 1.0, "sheltered": 1.2}
SNOW_DENSITY_DRIFT = 2.0  # kN/m³, 5.3.6(1) and 6.2(2)
