"""Strength curves of the Direct Strength Method for cold-formed steel, AISI 2004 appendix 1."""

from __future__ import annotations

import math

from calcbasis import Param, Source

POS = {"hard_min": 0.0, "hard_min_exclusive": True}

SCHAFER = Source(
    title="B. W. Schafer, Designing Cold-Formed Steel Using the Direct Strength Method, 18th International Specialty "
    "Conference on Cold-Formed Steel Structures, Orlando, 2006",
    publisher="Missouri University of Science and Technology",
    url="https://core.ac.uk/download/229100154.pdf",
    license_status="method_cited",
    section="equations 1.2.1-1 to 1.2.1-10 and 1.2.2-5 to 1.2.2-10 of AISI 2004 appendix 1, with the factors φ and Ω",
    note="Read as extracted text on 2026-12-22. The paper describes the AISI DSM Design Guide CF06-1 and prints the "
    "curves of the 2004 appendix. AISI S100 itself was not read, so check the edition you must follow. Method cited; "
    "text not reproduced.",
)


def local_strength(first: float, critical: float) -> float:
    """Local buckling with post-buckling reserve, interacting with the global strength ``first``."""
    if math.sqrt(first / critical) <= 0.776:
        return first
    x = (critical / first) ** 0.4
    return (1.0 - 0.15 * x) * x * first


def distortional_strength(first: float, critical: float, *, limit: float, factor: float, power: float) -> float:
    if math.sqrt(first / critical) <= limit:
        return first
    x = (critical / first) ** power
    return (1.0 - factor * x) * x * first


def basis_params(phi: str, omega: str) -> tuple[Param, Param]:
    return (
        Param(
            "design_basis",
            f"LRFD: φ = {phi}. ASD: Ω = {omega}. No default: it must match the loads.",
            kind="choice",
            choices=("LRFD", "ASD"),
        ),
        Param(
            "prequalified",
            "Whether the section lies within the geometric limits of the method (tables 1.1.1-1 and 1.1.1-2 of the "
            "appendix). If not, φ = 0.80 and Ω = 2.00 apply.",
            kind="choice",
            choices=("yes", "no"),
            default="no",
            default_reason="Lower strength, on the safe side.",
        ),
    )


def available(nominal: float, basis: str, prequalified: str, phi: float, omega: float) -> float:
    if prequalified == "no":
        phi, omega = 0.80, 2.00
    return phi * nominal if basis == "LRFD" else nominal / omega


def warn_missing(v, ctx, names: dict[str, tuple[str, str]]) -> None:
    for key, (code, text) in names.items():
        if v[key] is None:
            ctx.warn(code, text)
