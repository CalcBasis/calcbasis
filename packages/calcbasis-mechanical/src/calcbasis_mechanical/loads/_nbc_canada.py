"""Shared pieces of the calculations to the National Building Code of Canada 2025."""

from calcbasis import Param, Source

IMPORTANCE = {"low": 0.8, "normal": 1.0, "high": 1.15, "post_disaster": 1.25}
SERVICE = 0.6  # Tables 4.1.6.2. and 4.1.7.3.: every category at serviceability

CATEGORY = Param(
    "importance_category",
    "Importance category of the building.",
    kind="choice",
    choices=tuple(IMPORTANCE),
    default="normal",
    default_reason="Most buildings.",
)
LIMIT_STATE = Param(
    "limit_state",
    "Limit state: ultimate or serviceability.",
    kind="choice",
    choices=("ultimate", "serviceability"),
    default="ultimate",
    default_reason="Loads for strength.",
)


def nbc(section: str, note: str) -> Source:
    return Source(
        title="National Building Code of Canada 2025, Volume 1, Division B",
        publisher="National Research Council of Canada",
        license_status="method_cited",
        section=section,
        note=note + " Read from the full text on Government of Canada Publications (publications.gc.ca).",
    )


def warn_edition(ctx) -> None:
    ctx.warn(
        "edition",
        "The result follows the National Building Code of Canada 2025. Provinces adopt it at "
        "different dates and with changes: check what is in force for the project.",
    )
