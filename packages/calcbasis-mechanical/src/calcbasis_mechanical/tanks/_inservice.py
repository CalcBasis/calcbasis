"""Shared rules for tanks in service after API 653 (IDs T-70xx). Its formulas are in US units."""

from __future__ import annotations

from calcbasis import CalcError, Output, Param, Source

from ._common import GRAVITY_INPUT, positive

INCH = 25.4  # mm
FOOT = 0.3048  # m
KSI = 6.894757293168  # MPa
#: t·S·E = HOOP·H·D·G with t in mm, S in MPa, H and D in m: 2.6 in inches, lbf/in² and feet.
HOOP = 2.6 * INCH * KSI / 1000.0 / FOOT**2
LARGEST_DIAMETER = 200.0 * FOOT
SMALLEST_THICKNESS = 0.1 * INCH
LOW_STRESS = 7.0 * KSI
#: Points read from Figure 5-2 (thickness in inches, temperature in °F).
FIGURE_5_2 = (
    (0.50, 30.0),
    (0.55, 36.0),
    (0.60, 40.6),
    (0.65, 45.0),
    (0.70, 49.0),
    (0.75, 52.6),
    (0.80, 56.0),
    (0.85, 58.8),
    (0.88, 60.0),
)
OTHER_EDITIONS = (
    "Follows API 653, 3rd edition with Addendum 1 (2003). Later editions were not read; compare with the edition that "
    "applies to your tank."
)
INSPECTOR = "An authorized inspector and a tank engineer have to judge the findings. This is only the arithmetic."


def api653(section: str, note: str) -> Source:
    return Source(
        title=(
            "API Standard 653, Tank Inspection, Repair, Alteration, and Reconstruction, 3rd edition, December 2001, "
            "with Addendum 1 (September 2003)"
        ),
        publisher="American Petroleum Institute",
        license_status="method_cited",
        year=2003,
        section=section,
        url="https://law.resource.org/pub/us/cfr/ibr/002/api.653.2003.pdf",
        note=f"{note} Read in the copy that US federal regulations incorporate by reference (49 CFR 195).",
    )


def yes_no(name: str, text: str, default: str, reason: str) -> Param:
    return Param(name, text, kind="choice", choices=("yes", "no"), default=default, default_reason=reason)


YIELD = Param(
    "yield_strength",
    "Specified smallest yield strength of the plate.",
    unit="MPa",
    symbol="Y",
    default=206.8,
    default_reason="30,000 lbf/in², the value of API 653 for plates of unknown steel",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1000.0,
)
TENSILE = Param(
    "tensile_strength",
    "Specified smallest tensile strength of the plate. At most 551.6 MPa counts.",
    unit="MPa",
    symbol="T",
    default=379.2,
    default_reason="55,000 lbf/in², the value of API 653 for plates of unknown steel",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1500.0,
)
COURSE = Param(
    "course_position",
    "Place of the course: lower_two for the bottom and the second course, upper for all others.",
    kind="choice",
    choices=("lower_two", "upper"),
    default="lower_two",
    default_reason="the lower allowable stress, on the safe side",
)
JOINT_IN_SERVICE = Param(
    "joint_efficiency",
    "Original joint efficiency of the vertical welds. It is 1 for a spot away from welds by at least 25 mm and "
    "twice the plate thickness.",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
CONTENTS = GRAVITY_INPUT
PASSED = Output("acceptable", "1 = the rules are met, 0 = they are not.", "1", "k")


def allowable_stress(yield_strength: float, tensile: float, lower_two: bool) -> float:
    """Allowable product stress in MPa (4.3.3.1)."""
    tensile = min(tensile, 80.0 * KSI)
    if lower_two:
        return min(0.80 * yield_strength, 0.429 * tensile)
    return min(0.88 * yield_strength, 0.472 * tensile)


def test_stress(yield_strength: float, tensile: float, lower_two: bool) -> float:
    """Allowable stress in the hydrostatic test in MPa (4.3.3.2)."""
    tensile = min(tensile, 80.0 * KSI)
    if lower_two:
        return min(0.88 * yield_strength, 0.472 * tensile)
    return min(0.90 * yield_strength, 0.519 * tensile)


def check_diameter(calc_id: str, diameter: float) -> None:
    if diameter > LARGEST_DIAMETER * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: this formula of API 653 ends at a diameter of 61 m (200 ft).",
            hint="Use the variable-design-point method for larger tanks (API 653, 4.3.3.4).",
        )


def exemption_temperature(thickness: float) -> float | None:
    """Lowest shell temperature in °C that is safe for unknown steel (Figure 5-2), None up to 12.7 mm."""
    t = thickness / INCH
    if t <= 0.5 * (1.0 + 1e-9):
        return None
    if t >= FIGURE_5_2[-1][0]:
        return (60.0 - 32.0) / 1.8
    for (t0, f0), (t1, f1) in zip(FIGURE_5_2, FIGURE_5_2[1:], strict=False):
        if t <= t1:
            return (f0 + (f1 - f0) * (t - t0) / (t1 - t0) - 32.0) / 1.8
    raise AssertionError("unreachable")


def shell_stress(diameter: float, head: float, gravity: float, thickness: float) -> float:
    """Membrane stress in MPa from the full head at a spot (12.3.2.2.3)."""
    return HOOP * head * diameter * gravity / thickness


HEAD = positive("liquid_height", "Height of the highest liquid level above the spot or the lower edge.", "m", "H")
