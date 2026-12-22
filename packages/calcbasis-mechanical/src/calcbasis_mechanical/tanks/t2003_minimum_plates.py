"""mechanical/T-2003 — smallest plate thicknesses of a storage tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, minimum_shell, optional_zero, positive

CALC_ID = "mechanical/T-2003"
PARTS = (
    ("bottom_course", "bottom_course_minimum", "bottom shell course"),
    ("upper_course", "upper_course_minimum", "upper shell course"),
    ("bottom_plate", "bottom_plate_minimum", "bottom plate"),
    ("roof_plate", "roof_plate_minimum", "roof plate"),
)


def _formula(v, ctx):
    d = v["diameter"]
    result = {
        "bottom_course_minimum": minimum_shell(d, True),
        "upper_course_minimum": minimum_shell(d, False),
        "bottom_plate_minimum": 6.0 + v["bottom_allowance"],
        "roof_plate_minimum": 5.0 + v["roof_allowance"],
        "shell_maximum": 45.0,
    }
    ratios = []
    for name, least, text in PARTS:
        if v[name] is not None:
            ratios.append(result[least] / v[name])
            if ratios[-1] > 1.0 + 1e-9:
                ctx.warn(f"{name}_too_thin", f"The {text} needs at least {result[least]:g} mm, not {v[name]:g} mm.")
    for name in ("bottom_course", "upper_course"):
        if v[name] is not None and v[name] > 45.0:
            ctx.warn("above_plate_limit", "API 650 limits shell plates to 45 mm.")
    if ratios:
        result["utilization"] = 100.0 * max(ratios)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 minimum plate thickness of shell, bottom and roof",
        version="1.0.0",
        summary=(
            "Smallest nominal thickness of the shell courses, bottom plates and roof plates of a storage tank for its diameter, and "
            "a check of chosen plates against them."
        ),
        keywords=(
            "minimum shell thickness",
            "minimum bottom plate thickness",
            "minimum roof plate thickness",
            "thinnest plate for tank",
            "罐壁最小厚度",
            "罐底板最小厚度",
            "罐顶板最小厚度",
            "储罐最小板厚",
        ),
        inputs=(
            DIAMETER,
            optional_zero(
                "bottom_allowance", "Corrosion allowance of the bottom plates.", "mm", "CA_b", "no allowance given"
            ),
            optional_zero(
                "roof_allowance", "Corrosion allowance of the roof plates.", "mm", "CA_r", "no allowance given"
            ),
            positive(
                "bottom_course", "Nominal thickness of the bottom shell course to check.", "mm", "t_1", required=False
            ),
            positive(
                "upper_course", "Nominal thickness of the thinnest upper course to check.", "mm", "t_s", required=False
            ),
            positive("bottom_plate", "Nominal thickness of the bottom plates to check.", "mm", "t_b", required=False),
            positive("roof_plate", "Nominal thickness of the roof plates to check.", "mm", "t_r", required=False),
        ),
        outputs=(
            Output("bottom_course_minimum", "Smallest thickness of the bottom shell course.", "mm", "t_1min"),
            Output("upper_course_minimum", "Smallest thickness of the upper shell courses.", "mm", "t_smin"),
            Output("bottom_plate_minimum", "Smallest thickness of the bottom plates.", "mm", "t_bmin"),
            Output("roof_plate_minimum", "Smallest thickness of the roof plates.", "mm", "t_rmin"),
            Output("shell_maximum", "Largest thickness of shell plates.", "mm", "t_max"),
            Output("utilization", "Largest ratio of smallest to given thickness.", "percent", "η"),
        ),
        formulas=(
            "t_smin = 5 mm for D < 15 m, 6 mm for D < 36 m, 8 mm for D ≤ 60 m, 10 mm above",
            "t_1min = t_smin, but 6 mm for 3.2 m < D < 15 m",
            "t_bmin = 6 mm + CA_b, t_rmin = 5 mm + CA_r",
            "η = max(t_1min/t_1, t_smin/t_s, t_bmin/t_b, t_rmin/t_r)",
        ),
        assumptions=("Thicknesses that a shell needs to be erected and to stay in shape, whatever the load.",),
        limitations=(
            OTHER_EDITIONS,
            "The loads often ask for more; see mechanical/T-2001 for the shell and mechanical/T-4001 or T-4002 for the roof.",
            "Annular plates under a shell with high stress are thicker, see mechanical/T-3001.",
            "The purchaser may ask for more or agree to a thinner plate in some cases that the standard names.",
        ),
        sources=(
            api650("4.2.1.4, 5.4.1, 5.6.1.1 and 5.10.2.2", "Smallest and largest nominal thicknesses in SI units."),
        ),
        related=("mechanical/T-2001", "mechanical/T-3001", "mechanical/T-4001"),
        formula=_formula,
    )
)
