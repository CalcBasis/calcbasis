"""Shared sources of the vibration isolation and buffer calculations (M-560x)."""

from __future__ import annotations

from calcbasis import Param, Source

ISOLATION = Source(
    title="Vibration of a mass on springs and dampers",
    license_status="own_derivation",
    note="Equations of motion of a rigid body on linear springs. The steady answer to a harmonic force gives the transmissibility "
    "√((1 + (2·ζ·r)²)/((1 − r²)² + (2·ζ·r)²)). Checked against the solution in complex numbers and, for several mounts, "
    "against the eigenvalues of the mass and stiffness matrices.",
)
ENERGY = Source(
    title="Energy balance of a body stopped by a buffer",
    license_status="own_derivation",
    note="The buffer takes the kinetic energy and the work of all forces that still push while it is compressed. The largest "
    "force follows from the work and the share of the force–stroke rectangle that the buffer fills. Checked by "
    "numerical integration of the motion.",
)

GRAVITY = 9.80665

DAMPING = Param(
    "damping_ratio",
    "Damping ratio of the mounts, from their data sheet: actual over critical damping.",
    symbol="ζ",
    default=0.05,
    default_reason="lightly damped rubber mounts",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
