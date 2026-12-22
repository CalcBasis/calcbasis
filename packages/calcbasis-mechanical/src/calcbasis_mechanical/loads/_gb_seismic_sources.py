"""Sources shared by the GB seismic-action calculations (L-8xxx)."""

from __future__ import annotations

from calcbasis import Source

GB_55002_42 = Source(
    title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.2.2, Tables 4.2.2-1 and 4.2.2-2",
    note="αmax not less than 0.04, 0.08, 0.12, 0.16, 0.24, 0.32 (frequent), 0.12, 0.23, 0.34, 0.45, 0.68, "
    "0.90 (fortification) and 0.28, 0.50, 0.72, 0.90, 1.20, 1.40 (rare) for 0.05g to 0.40g; Tg 0.20, 0.25, "
    "0.35, 0.45, 0.65 s (group 1), 0.25, 0.30, 0.40, 0.55, 0.75 s (group 2) and 0.30, 0.35, 0.45, 0.65, "
    "0.90 s (group 3) for site classes I0, I1, II, III and IV, plus 0.05 s for rare earthquakes; damping "
    "ratio 0.05 unless a code says otherwise. Read from a public full-text copy with commentary "
    "(yuanlin8.com building code library).",
)
GB_50011_515 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.1.4 note, 5.1.5, expressions (5.1.5-1) to (5.1.5-3), Figure 5.1.5",
    note="Curve: rising line from 0.45αmax at T = 0 to η2αmax at 0.1 s, plateau η2αmax to Tg, "
    "(Tg/T)^γ η2αmax to 5Tg, [η2 0.2^γ − η1(T − 5Tg)]αmax to 6 s; γ = 0.9 + (0.05 − ζ)/(0.3 + 6ζ), "
    "η1 = 0.02 + (0.05 − ζ)/(4 + 32ζ) not below 0, η2 = 1 + (0.05 − ζ)/(0.08 + 1.6ζ) not below 0.55; periods "
    "above 6 s need special study. Read from the formula images of a public full-text copy "
    "(yuanlin8.com building code library).",
)


def gb50011(section: str, note: str) -> Source:
    return Source(
        title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy (yuanlin8.com building code library).",
    )


def gb55002(section: str, note: str) -> Source:
    return Source(
        title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy with commentary (yuanlin8.com building code library).",
    )
