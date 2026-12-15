"""Shared pieces for the AISC 360 bolt calculations."""

from __future__ import annotations

from calcbasis import Param, Source

AISC_360_BOLTS = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, section J3 (bolts)",
    publisher="AISC",
    license_status="method_cited",
    note="Nominal strengths and resistance and safety factors for bolts and bolt holes. Method cited; text and "
    "tables not reproduced.",
)

DESIGN_BASIS = Param(
    "design_basis",
    "LRFD (available strength φ·R_n, compared with factored loads) or ASD (R_n / Ω, compared with service "
    "loads). No default: it must match the load combinations used.",
    kind="choice",
    choices=("LRFD", "ASD"),
)


def available(nominal: float, basis: str, phi: float = 0.75, omega: float = 2.00) -> float:
    return phi * nominal if basis == "LRFD" else nominal / omega
