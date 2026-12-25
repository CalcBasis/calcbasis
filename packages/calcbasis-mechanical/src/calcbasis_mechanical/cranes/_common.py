"""Shared sources, inputs and small rules of the crane structure calculations (IDs K-1xxx to K-8xxx)."""

from __future__ import annotations

from collections.abc import Sequence

from calcbasis import Param, Source

GRAVITY = 9.80665
AIR = 0.613  # Pa per (m/s)², ISO 4302 clause 2
BIS = "https://law.resource.org/pub/in/bis/S08/"
OLD_ISO = (
    "Follows the edition named under the sources, read in its identical Indian adoption. Newer editions were not "
    "read; compare with the edition that applies to your crane."
)
INDIAN = "Follows the Indian Standard IS 807:2006. Other crane codes use other limits."
JAPAN = (
    "Follows the Japanese structural standard for cranes, read on the website of the ministry in December 2026. Its "
    "latest change applies from 1 April 2027. Compare with the text that applies to your crane."
)
BUREAU = (
    "Follows Bureau Veritas rules NR526, consolidated edition of July 2026. Other class societies use other factors."
)
STATICS = Source(
    title="Statics of rigid bodies",
    license_status="own_derivation",
    note="Balance of forces and moments, derived for this page.",
)
DYNAMICS = Source(
    title="Dynamics of rigid bodies and of a swinging mass",
    license_status="own_derivation",
    note="Equations of motion, derived for this page.",
)


def iso(number: str, year: int, title: str, indian: str, file: str, section: str, note: str) -> Source:
    return Source(
        title=f"ISO {number}:{year}, {title}",
        publisher="International Organization for Standardization",
        license_status="method_cited",
        year=year,
        section=section,
        url=f"{BIS}{file}.pdf",
        note=f"{note} Read in the identical Indian Standard {indian}.",
    )


def iso4302(section: str, note: str) -> Source:
    return iso("4302", 1981, "Cranes: Wind load assessment", "IS 14467:1997", "is.14467.1997", section, note)


def is807(section: str, note: str) -> Source:
    return Source(
        title="IS 807:2006, Design, erection and testing (structural portion) of cranes and hoists: Code of practice",
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        year=2006,
        section=section,
        url=f"{BIS}is.807.2006.pdf",
        note=note,
    )


def japan(section: str, note: str) -> Source:
    return Source(
        title="Structural standard for cranes (クレーン構造規格)",
        publisher="Ministry of Health, Labour and Welfare, Japan",
        license_status="method_cited",
        year=2026,
        section=section,
        url="https://www.mhlw.go.jp/web/t_doc?dataId=74022010",
        note=note,
    )


def bureau(section: str, note: str) -> Source:
    return Source(
        title="NR526, Rules for the certification of lifting appliances onboard ships and offshore units",
        publisher="Bureau Veritas",
        license_status="method_cited",
        year=2026,
        section=section,
        url="https://rulesexplorer-docs.bureauveritas.com/documents/nr526/jul2026/526-NR_Consolidated_2026-07.pdf",
        note=note,
    )


def positive(name: str, text: str, unit: str | None, symbol: str, required: bool = True, **more) -> Param:
    return Param(
        name, text, unit=unit or "1", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True, **more
    )


def optional_zero(name: str, text: str, unit: str | None, symbol: str, reason: str, **more) -> Param:
    return Param(name, text, unit=unit or "1", symbol=symbol, default=0.0, default_reason=reason, hard_min=0.0, **more)


def interpolate(x: float, xs: Sequence[float], ys: Sequence[float]) -> float:
    """Linear interpolation; the end values hold outside the range."""
    if x <= xs[0]:
        return ys[0]
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


SOLIDITY = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)
SPACING = (0.5, 1.0, 2.0, 4.0, 5.0, 6.0)
SHIELDING = (
    (0.75, 0.40, 0.32, 0.21, 0.15, 0.10),
    (0.92, 0.75, 0.59, 0.43, 0.25, 0.10),
    (0.95, 0.80, 0.63, 0.50, 0.33, 0.20),
    (1.00, 0.88, 0.76, 0.66, 0.55, 0.45),
    (1.00, 0.95, 0.88, 0.81, 0.75, 0.68),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
)


def shielding(spacing: float, solidity: float) -> float:
    """Shielding factor η of ISO 4302 for a frame behind another one."""
    return interpolate(spacing, SPACING, [interpolate(solidity, SOLIDITY, row) for row in SHIELDING])
