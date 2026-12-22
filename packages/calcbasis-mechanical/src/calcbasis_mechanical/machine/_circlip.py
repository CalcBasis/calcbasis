"""Shared inputs of the retaining ring calculations (M-2506 to M-2508)."""

from __future__ import annotations

from calcbasis import Param, Source

from ._drive import positive

BENDING = Source(
    title="Open ring as a curved bar",
    license_status="own_derivation",
    note="Bending of a thin ring that is open at the ends. The gap grows by π times the change of the diameter. A ring of even width "
    "opened by a force pair F at its ends has the moment F·R·(1 − cos θ), θ from the ends; a ring whose section modulus follows this "
    "moment (width tapered to the ends) stays round and has the same change of curvature everywhere.",
)
SHAPE = Param(
    "ring_shape",
    "tapered: the ring gets narrower towards its ends and stays round (usual circlip); even: same width all around (snap ring of wire "
    "or strip).",
    kind="choice",
    choices=("tapered", "even"),
    default="tapered",
    default_reason="usual circlip with lugs",
)
FREE = positive("free_diameter", "Inside diameter of the free ring.", "mm", "d_3")
GROOVE = positive("groove_diameter", "Diameter of the groove in the shaft.", "mm", "d_2")
WIDTH = positive("ring_width", "Radial width of the ring opposite its ends.", "mm", "b")
