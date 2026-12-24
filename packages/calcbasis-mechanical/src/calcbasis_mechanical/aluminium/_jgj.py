"""Shared parts of the calculations to JGJ 102-2003 (glass curtain walls) and JGJ 386-2016 (aluminium formwork). Formulas
were read from the formula images of a public online copy."""

from __future__ import annotations

from calcbasis import Source

J102_NOTE = (
    "Based on JGJ 102-2003. Since 1 March 2023 some of its clauses are withdrawn in favour of GB 55031-2022, the general "
    "code for civil buildings. Check which rules apply to your project."
)
J386_NOTE = (
    "Based on JGJ 386-2016 for formwork of aluminium alloy. Loads and their factors follow GB 50666; check which "
    "editions apply to your project."
)
COPY = " Method cited; text not reproduced. Read from a public online copy with the formula images on 2026-12-23."


def jgj102(section: str, note: str) -> Source:
    return Source(
        title="JGJ 102-2003, Technical code for glass curtain wall engineering (玻璃幕墙工程技术规范)",
        publisher="Ministry of Construction of the PRC",
        license_status="method_cited",
        section=section,
        note=note + COPY,
    )


def jgj386(section: str, note: str) -> Source:
    return Source(
        title="JGJ 386-2016, Technical specification for combined aluminium alloy formwork (组合铝合金模板工程技术规程)",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + COPY,
    )
