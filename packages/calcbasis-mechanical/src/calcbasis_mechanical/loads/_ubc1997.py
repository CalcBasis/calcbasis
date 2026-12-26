"""Shared pieces of the calculations to the 1997 Uniform Building Code."""

from calcbasis import Param, Source

COMPARISON = Source(
    title="1997 Uniform Building Code, earthquake provisions, as set out beside the 1997 NEHRP Provisions in NIST GCR 01-822",
    publisher="National Institute of Standards and Technology",
    license_status="public_domain",
    year=2001,
    section="Table 1, UBC 1630 and 1632",
    note="Sections 1630.1.1, 1630.2 to 1630.10 and 1632.2 of the code, quoted by the comparison (PB2002-100395).",
)
CA = Param(
    "ca",
    "Seismic coefficient C_a from Table 16-Q for the zone and the soil profile; in zone 4 with N_a.",
    symbol="C_a",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


def warn_ubc(ctx) -> None:
    ctx.warn(
        "edition",
        "The Uniform Building Code of 1997 was the last edition; the International Building Code replaced it. "
        "Use it only where a contract or a local rule still names it.",
    )
