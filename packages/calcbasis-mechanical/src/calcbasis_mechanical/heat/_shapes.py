"""Shape factors of bodies buried in a large solid: sources and series shared by H-1201 and H-1202."""

from __future__ import annotations

import math

from ._common import _ahtt, own

AHTT_SHAPE = _ahtt(
    "Section 5.7, table 5.4, example 5.11",
    "Read for the shape factors of cylinders, spheres, discs and ellipsoids; the numbers of the example are used as a "
    "verification case. Its equation for a sphere near a plane is the first term of the series used here.",
)
IMAGES = own(
    "Sphere near a plane by images",
    "The sum over the images of a sphere in a plane, or in an equal sphere, solves the equation of conduction exactly.",
)


def sphere_near_plane(radius: float, depth: float, insulated: bool) -> float:
    """Shape factor in m of a sphere with its centre at this depth; the plane has one temperature or is insulated."""
    a = math.acosh(depth / radius)
    total, n = 0.0, 1
    while True:
        x = n * a
        term = 1.0 / math.sinh(x) if x < 700.0 else 0.0
        total += -term if insulated and n % 2 == 0 else term
        if term < 1e-13 * total or n >= 200000:
            break
        n += 1
    return 4.0 * math.pi * radius * math.sinh(a) * total
