"""Source and design basis shared by the calculations after AISI S100-16."""

from __future__ import annotations

from calcbasis import Param, Source

E_STEEL = 203_000.0  # MPa, 29,500 ksi
G_STEEL = 78_000.0  # MPa, 11,300 ksi


def s100(section: str, note: str = "") -> Source:
    return Source(
        title="AISI S100-16 (2020), North American Specification for the Design of Cold-Formed Steel Structural Members",
        publisher="American Iron and Steel Institute",
        url="https://www.buildusingsteel.org/wp-content/uploads/2023/06/AISI-S100-16-2020.pdf",
        license_status="method_cited",
        section=section,
        note=("Read on 2026-12-23 from the copy that the institute publishes. Text not reproduced. " + note).strip(),
    )


def s240(section: str) -> Source:
    return Source(
        title="AISI S240-20, North American Standard for Cold-Formed Steel Structural Framing",
        publisher="American Iron and Steel Institute",
        url="https://www.buildusingsteel.org/aisi-design-standards-s100-s200-s300-s400-series/",
        license_status="method_cited",
        section=section,
        note="Read on 2026-12-23 from the copy that the institute publishes. Text not reproduced.",
    )


def s400(section: str) -> Source:
    return Source(
        title="AISI S400-20, North American Standard for Seismic Design of Cold-Formed Steel Structural Systems",
        publisher="American Iron and Steel Institute",
        url="https://www.buildusingsteel.org/aisi-design-standards-s100-s200-s300-s400-series/",
        license_status="method_cited",
        section=section,
        note="Read on 2026-12-23 from the copy that the institute publishes. Text not reproduced.",
    )


def basis_param() -> Param:
    return Param(
        "design_basis",
        "LRFD (factored loads, USA and Mexico), ASD (service loads) or LSD (factored loads, Canada).",
        kind="choice",
        choices=("LRFD", "ASD", "LSD"),
    )


def available(nominal: float, basis: str, factors: tuple[float, float, float]) -> float:
    """Nominal strength times φ (LRFD), over Ω (ASD) or times φ (LSD); factors are given in that order."""
    lrfd, asd, lsd = factors
    return nominal / asd if basis == "ASD" else nominal * (lrfd if basis == "LRFD" else lsd)
