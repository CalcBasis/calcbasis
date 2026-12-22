"""Shared arithmetic of bearing rings on their seats (M-3010, M-3216)."""

from __future__ import annotations

from calcbasis import Source

LAME = Source(
    title="Bearing rings as plain cylinders in their fits (Lamé)",
    license_status="own_derivation",
    note="Each ring is a plain cylinder between its seat and the mean diameter of its race. A pressure p at the seat d moves the race of the diameter D_r "
    "by 2·p·d²·D_r/(|D_r² − d²|·E); p follows from the interference and the give of both parts.",
)


def inner_ring(seat: float, race: float, bore: float, e: float) -> tuple[float, float, float]:
    """(pressure per interference, growth of the race per interference, hoop stress at the bore per pressure).

    Shaft and ring have the same modulus and Poisson's ratio.
    """
    ring = (race**2 + seat**2) / (race**2 - seat**2)
    shaft = (seat**2 + bore**2) / (seat**2 - bore**2)
    pressure = e / (seat * (ring + shaft))
    return pressure, 2.0 * pressure * seat**2 * race / ((race**2 - seat**2) * e), ring


def outer_ring(
    seat: float, race: float, outside: float, e: float, nu: float, house_e: float, house_nu: float
) -> tuple[float, float]:
    """(pressure per interference, shrinking of the race per interference)."""
    ring = (seat**2 + race**2) / (seat**2 - race**2)
    house = (outside**2 + seat**2) / (outside**2 - seat**2)
    pressure = 1.0 / (seat * ((house + house_nu) / house_e + (ring - nu) / e))
    return pressure, 2.0 * pressure * seat**2 * race / ((seat**2 - race**2) * e)
