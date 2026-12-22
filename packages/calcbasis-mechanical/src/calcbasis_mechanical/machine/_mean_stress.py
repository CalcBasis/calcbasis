"""Shared sources and arithmetic of the mean stress and S-N calculations (M-1302 to M-1304)."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

KALLURI = Source(
    title="Kalluri, S.; McGaw, M. A.: Effect of Tensile Mean Stress on Fatigue Behavior of Single-Crystal and "
    "Directionally Solidified Superalloys (NASA TM-103644)",
    publisher="NASA, 1990",
    license_status="public_domain",
    section="Background, equations 1 to 6",
    url="https://ntrs.nasa.gov/api/citations/19910009139/downloads/19910009139.pdf",
    note="States the lines of Goodman, Gerber, Soderberg and Morrow for any fatigue life and what each suits: "
    "Soderberg is conservative for most alloys, Goodman good for brittle and conservative for ductile alloys, Gerber "
    "good for ductile alloys.",
)
FIGGE = Source(
    title="Figge, I. E.: An Empirical Equation Relating Fatigue Limit and Mean Stress (NASA TN D-3883)",
    publisher="NASA, 1967",
    license_status="public_domain",
    section="Appendix A",
    url="https://ntrs.nasa.gov/api/citations/19670013957/downloads/19670013957.pdf",
    note="Gives the Gerber parabola and the Goodman line against test data and notes that the parabola does not hold "
    "for compressive mean stress.",
)


def amplitude_param(text: str = "Stress amplitude, half the range from the smallest to the largest stress.") -> Param:
    return Param(
        "stress_amplitude", text, unit="MPa", symbol="σ_a", hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


def check_static(calc_id: str, amplitude: float, mean: float, tensile: float) -> None:
    if mean + amplitude >= tensile:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the largest stress {mean + amplitude:g} MPa reaches the tensile strength {tensile:g} MPa.",
            hint="The part breaks at the first load. Check the stresses or use a stronger material.",
        )
