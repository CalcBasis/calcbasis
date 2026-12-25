"""Temperature sensors: sources and data shared by the calculations H-9301 to H-9305."""

from __future__ import annotations

from calcbasis import Source

from ._common import own


def nasa_probe(section: str, note: str) -> Source:
    return Source(
        title="NASA TP-1099: Recovery and radiation corrections and time constants of several sizes of shielded and "
        "unshielded thermocouple probes for measuring gas temperature",
        publisher="G. E. Glawe, R. Holanda and L. N. Krause, NASA Lewis Research Center",
        year=1978,
        license_status="method_cited",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19780007520/downloads/19780007520.pdf",
        note=note,
    )


def thermometry(section: str, note: str) -> Source:
    return Source(
        title="NASA TM X-68251: Heat conduction errors and time lag in cryogenic thermometer installations",
        publisher="I. Warshawsky, NASA Lewis Research Center",
        year=1973,
        license_status="method_cited",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19730016750/downloads/19730016750.pdf",
        note=note,
    )


BALANCE = own(
    "Heat balance of a sensor that sees a wall of another temperature",
    "Derived from convection and the exchange of a small grey body with its surroundings; no empirical constant.",
)
REFERENCE_PRESSURE = 0.1  # MPa, total pressure of the correlations
REFERENCE_TEMPERATURE = 555.0  # K


def flow_factor(mach: float, pressure: float) -> float:
    """Square root of Mach number times total pressure over the reference pressure."""
    return (mach * pressure / REFERENCE_PRESSURE) ** 0.5


def check_tested(ctx, mach: float, pressure: float, kelvin: float) -> None:
    """The correlations rest on tests in this range."""
    if not (0.2 <= mach <= 0.9 and 0.03 <= pressure <= 0.22 and 800.0 <= kelvin <= 1430.0):
        ctx.warn(
            "outside_tests",
            "The probes were tested at Mach 0.2 to 0.9, 0.03 MPa to 0.22 MPa and, in hot gas, 800 K to 1430 K.",
        )
