"""Shared rules of AASHTO LRFD 6.10 for plate girders, as worked out in the FHWA Steel Bridge Design Handbook."""

from __future__ import annotations

from math import pi, sqrt


def flange_radius(width: float, thickness: float, web_compression: float, web: float) -> float:
    """Effective radius of gyration r_t of the compression flange (6.10.8.2.3-9)."""
    return width / sqrt(12.0 * (1.0 + web_compression * web / (3.0 * width * thickness)))


def lateral_torsional_stress(cb: float, rb: float, e: float, length: float, radius: float) -> float:
    """Elastic lateral torsional buckling stress F_cr (6.10.8.2.3-8)."""
    return cb * rb * pi**2 * e / (length / radius) ** 2


def shear_ratio(slenderness: float, e: float, k: float, fy: float) -> float:
    """Shear buckling over shear yielding, C (6.10.9.3.2-4 to -6)."""
    root = sqrt(e * k / fy)
    if slenderness <= 1.12 * root:
        return 1.0
    if slenderness <= 1.40 * root:
        return 1.12 * root / slenderness
    return 1.57 * e * k / (fy * slenderness**2)


def moment_gradient(ratio: float) -> float:
    """Moment gradient factor C_b from the ratio of the end moments (6.10.8.2.3-7 and A6.3.3-7)."""
    return min(1.75 - 1.05 * ratio + 0.3 * ratio**2, 2.3)


def onset_stress(fyc: float, fyw: float, tension: float | None = None) -> float:
    """Stress F_yr at the nominal onset of yielding (6.10.8.2.2 and A6.3.2)."""
    return max(min(0.7 * fyc, fyw, fyc if tension is None else tension), 0.5 * fyc)


def column_strength(squash: float, elastic: float) -> float:
    """Nominal compressive resistance P_n from P_o and the elastic buckling load P_e (6.9.4.1.1 and 6.9.5.1)."""
    if elastic >= 0.44 * squash:
        return 0.658 ** (squash / elastic) * squash
    return 0.877 * elastic
