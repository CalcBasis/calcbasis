"""mechanical/T-7007 — brittle fracture assessment of an existing tank (API 653)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DIAMETER, positive
from ._inservice import (
    CONTENTS,
    HEAD,
    HOOP,
    INCH,
    INSPECTOR,
    LOW_STRESS,
    OTHER_EDITIONS,
    api653,
    exemption_temperature,
    shell_stress,
    yes_no,
)

CALC_ID = "mechanical/T-7007"


def _formula(v, ctx):
    d, g, plate = v["diameter"], v["specific_gravity"], v["stressed_thickness"]
    stress = shell_stress(d, v["liquid_height"], g, plate)
    needed = exemption_temperature(v["shell_thickness"])
    warm = v["metal_temperature"] >= (60.0 - 32.0) / 1.8 - 1e-9
    repairs = v["repairs_to_standard"] == "yes"
    steps = (
        (1, repairs and v["built_to_api650"] == "yes"),
        (3, repairs and v["hydrotest_passed"] == "yes"),
        (4, v["shell_thickness"] <= 0.5 * INCH * (1.0 + 1e-9)),
        (5, warm),
        (6, stress < LOW_STRESS),
        (7, v["tough_steel"] == "yes" or needed is None or v["metal_temperature"] >= needed - 1e-9),
        (8, v["full_in_cold"] == "yes"),
    )
    step = next((number for number, met in steps if met), 9)
    if step == 9:
        ctx.warn(
            "assessment_needed",
            "No step of the assessment clears the tank. Do a hydrostatic test, or limit the level or the temperature.",
        )
    if step in (4, 7):
        ctx.warn("shell_check_needed", "This step counts only if the shell also passes the thickness check of API 653.")
    out = {
        "acceptable": 0.0 if step == 9 else 1.0,
        "deciding_step": float(step),
        "shell_stress": stress,
        "low_stress_height": LOW_STRESS * plate / (HOOP * d * g),
    }
    if needed is not None:
        out["exemption_temperature"] = needed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 brittle fracture assessment of a tank",
        version="1.0.0",
        summary=(
            "Goes through the decision tree for brittle fracture of an old storage tank: standard, water test, thickness, "
            "metal temperature, stress, steel and history, and names the step that clears it."
        ),
        keywords=(
            "API 653 brittle fracture",
            "tank cold weather fracture assessment",
            "exemption curve unknown toughness",
            "7 ksi membrane stress tank",
            "储罐脆性断裂",
            "旧储罐低温脆断",
            "豁免曲线",
        ),
        inputs=(
            DIAMETER,
            HEAD,
            CONTENTS,
            positive("shell_thickness", "Original nominal thickness of the thickest shell plate.", "mm", "t_o"),
            positive("stressed_thickness", "Present thickness at the spot with the highest stress.", "mm", "t"),
            Param(
                "metal_temperature",
                "Lowest metal temperature of the shell in service. For a tank without heating the design metal temperature.",
                unit="degC",
                symbol="T_m",
                hard_min=-100.0,
                hard_max=260.0,
            ),
            yes_no(
                "built_to_api650",
                "Built to API 650, 7th edition or later, and good for the present service?",
                "no",
                "not known, on the safe side",
            ),
            yes_no(
                "hydrotest_passed",
                "Has a water test proved the tank for the present service?",
                "no",
                "not known, on the safe side",
            ),
            yes_no(
                "tough_steel", "Does the steel meet the curves of API 650 at this temperature?", "no", "unknown steel"
            ),
            yes_no(
                "full_in_cold",
                "Was the tank already full at the lowest one-day mean temperature of its site?",
                "no",
                "not known, on the safe side",
            ),
            yes_no(
                "repairs_to_standard", "Were all repairs and changes made to API 653?", "yes", "no other repairs known"
            ),
        ),
        outputs=(
            Output("acceptable", "1 = the tank may stay in use, 0 = more is needed.", "1", "k"),
            Output("deciding_step", "First step of Figure 5-1 that clears the tank, 9 if none does.", "1", "n"),
            Output("shell_stress", "Membrane stress in the shell.", "MPa", "σ"),
            Output("low_stress_height", "Liquid height above the spot at 48.3 MPa (7,000 lbf/in²).", "m", "H_7"),
            Output("exemption_temperature", "Lowest safe temperature for unknown steel.", "degC", "T_x"),
        ),
        formulas=(
            "σ = 4.90·H·D·G/t, D and H in m, t in mm, σ in MPa",
            "k = 1 with the first true step n: 1 built to API 650, 3 water test, 4 t_o ≤ 12.7 mm, 5 T_m ≥ 15.6 °C, "
            "6 σ < 48.3 MPa, 7 steel or T_m ≥ T_x, 8 full in the cold",
            "T_x from Figure 5-2: −1.1 °C at 12.7 mm, 9.4 °C at 17.8 mm, 15.6 °C from 22.4 mm",
            "H_7 = 48.3·t/(4.90·D·G)",
        ),
        assumptions=(
            "T_x is read from the printed curve, to about 0.6 °C.",
            "The stress takes the full height of liquid, without the 0.305 m of the 1-foot method.",
        ),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "A change to a colder or heavier product counts as new service: earlier proof no longer holds.",
            "Not a fracture mechanics analysis. Known cracks need their own assessment.",
        ),
        sources=(api653("Section 5, Figures 5-1 and 5-2", "Decision tree, limits, curve for unknown steel."),),
        related=("mechanical/T-7008", "mechanical/T-7009", "mechanical/T-7001"),
        formula=_formula,
    )
)
