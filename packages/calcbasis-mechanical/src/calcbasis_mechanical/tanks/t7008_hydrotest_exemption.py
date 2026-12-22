"""mechanical/T-7008 — is a water test needed after a tank repair? (API 653)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, positive
from ._inservice import (
    CONTENTS,
    HEAD,
    INCH,
    INSPECTOR,
    LOW_STRESS,
    OTHER_EDITIONS,
    api653,
    exemption_temperature,
    shell_stress,
    yes_no,
)

CALC_ID = "mechanical/T-7008"
SIZED = ("shell_opening", "bottom_opening", "shell_plate", "annular_plate", "vertical_weld")
WORK = ("reconstruction", *SIZED, "new_bottom", "shell_to_bottom_weld", "jacking")


def _formula(v, ctx):
    work, size = v["work"], v["size"]
    if work in SIZED and size is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {work} needs a size.",
            hint="Give the nominal opening, the longest side of the plate, the weld length, or the distance to the shell.",
        )
    limit = 12.0 * INCH * (1.0 + 1e-9)
    if work == "bottom_opening":
        major = size <= limit
    elif work in SIZED:
        major = size > limit
    elif work == "new_bottom":
        major = v["critical_zone_untouched"] == "no"
    else:
        major = True
    stress = shell_stress(v["diameter"], v["liquid_height"], v["specific_gravity"], v["shell_thickness"])
    needed = exemption_temperature(v["shell_thickness"])
    steel = (
        1.0
        if v["meets_api650_toughness"] == "yes"
        else 2.0
        if needed is None or v["metal_temperature"] >= needed - 1e-9
        else 3.0
        if stress <= LOW_STRESS * (1.0 + 1e-9)
        else 0.0
    )
    exempt = v["approved"] == "yes" and v["work_rules_met"] == "yes" and work != "reconstruction"
    if work != "shell_to_bottom_weld":
        exempt = exempt and steel > 0.0
    test = major and not exempt
    if v["more_severe_service"] == "yes":
        test = True
        ctx.warn(
            "more_severe_service", "The new service is more severe, so an engineer has to judge the need for a test."
        )
    if major and exempt:
        ctx.warn("exempt", "Major work without a test: keep the written approval of the engineer and the owner.")
    if major and steel == 0.0 and work not in ("reconstruction", "shell_to_bottom_weld"):
        ctx.warn("steel_not_proven", "The old steel meets none of the three conditions, so the exemption is lost.")
    return {
        "test_required": 1.0 if test else 0.0,
        "major_work": 1.0 if major else 0.0,
        "steel_condition": steel,
        "shell_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 653 hydrostatic test after a tank repair",
        version="1.0.0",
        summary=(
            "Decides whether a repair or change of a storage tank is major work and whether a full water test is needed or "
            "the exemption of API 653 can be used."
        ),
        keywords=(
            "API 653 hydrotest exemption",
            "major repair major alteration tank",
            "is a hydrotest needed after tank repair",
            "tank repair water test",
            "储罐修理后水压试验",
            "免做充水试验",
            "重大修理储罐",
        ),
        inputs=(
            Param("work", "Kind of work.", kind="choice", choices=WORK),
            Param(
                "size",
                "Nominal size of the opening, longest side of the plate, length of vertical or radial weld replaced over more than "
                "half its thickness, or distance of a bottom opening from the shell.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_max=100000.0,
            ),
            DIAMETER,
            HEAD,
            CONTENTS,
            positive("shell_thickness", "Shell thickness at the repair.", "mm", "t"),
            Param(
                "metal_temperature",
                "Lowest metal temperature of the shell in service.",
                unit="degC",
                symbol="T_m",
                hard_min=-100.0,
                hard_max=260.0,
            ),
            yes_no(
                "meets_api650_toughness",
                "Does the old steel meet API 650, 7th edition or later?",
                "no",
                "unknown steel",
            ),
            yes_no(
                "critical_zone_untouched",
                "New bottom only: foundation not disturbed, annular ring intact, no welding within 76 mm of the shell?",
                "no",
                "not given, on the safe side",
            ),
            yes_no(
                "approved",
                "Have an engineer and the owner approved the exemption in writing?",
                "no",
                "no approval given",
            ),
            yes_no(
                "work_rules_met",
                "Are the welding, material and examination rules of 12.3.2 for this work met?",
                "no",
                "not given, on the safe side",
            ),
            yes_no("more_severe_service", "Does the tank get a more severe service?", "no", "same service"),
        ),
        outputs=(
            Output("test_required", "1 = a full water test for 24 hours is needed, 0 = it is not.", "1", "k"),
            Output("major_work", "1 = major repair or alteration, 0 = not.", "1", "m"),
            Output(
                "steel_condition",
                "Condition the old steel meets: 1 = API 650, 2 = Figure 5-2, 3 = low stress, 0 = none.",
                "1",
                "c",
            ),
            Output("shell_stress", "Stress in the shell at the repair.", "MPa", "σ"),
        ),
        formulas=(
            "m = 1 for: rebuilding; openings, plates or welds with a > 305 mm; bottom openings with a ≤ 305 mm from the shell; "
            "a new bottom that disturbs the edge; work on the weld of shell and bottom; jacking",
            "σ = 4.90·H·D·G/t, D and H in m, t in mm, σ in MPa",
            "c = 1 steel to API 650, 2 safe side of Figure 5-2, 3 σ ≤ 48.3 MPa",
            "k = 1 if m = 1 without approval, work rules and c ≥ 1; always after rebuilding",
        ),
        assumptions=(
            "Openings and shell plates lie below the design liquid level.",
            "Figure 5-2 is read from the printed curve, to about 0.6 °C.",
        ),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "The detailed rules of 12.3.2 are one yes or no here; go through them in the standard.",
            "A fitness-for-service evaluation can also replace the test and is not covered.",
        ),
        sources=(api653("12.3.1 and 12.3.2", "Major work, exemption, conditions for the old steel."),),
        related=("mechanical/T-7007", "mechanical/T-7003", "mechanical/T-2009"),
        formula=_formula,
    )
)
