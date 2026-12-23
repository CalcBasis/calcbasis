"""mechanical/T-9001 — small horizontal steel tank above ground (UL 142)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, WATER, positive
from ._yard import GALLON, INCH, UL142_EDITION, ul142

CALC_ID = "mechanical/T-9001"
# Largest volume in US gallons, largest diameter in inches, nominal and smallest measured thickness in inches.
PLATES = (
    (550.0, 48.0, 0.105, 0.093),
    (1100.0, 64.0, 0.135, 0.123),
    (9000.0, 76.0, 0.179, 0.167),
    (35000.0, 144.0, 0.250, 0.240),
    (50000.0, 144.0, 0.375, 0.365),
)


def _formula(v, ctx):
    d, length = v["diameter"], v["length"]
    volume = math.pi / 4.0 * d**2 * length
    gallons, inches = volume / GALLON, d * 1000.0 / INCH
    fits = [row for row in PLATES if gallons <= row[0] * (1.0 + 1e-9) and inches <= row[1] * (1.0 + 1e-9)]
    if not fits:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: UL 142 covers horizontal tanks up to 50,000 US gallons (189 m³) and 144 in (3.66 m).",
            hint="Use a pressure vessel or tank code for larger tanks.",
        )
    if not 1.0 - 1e-9 <= length / d <= 6.0 * (1.0 + 1e-9):
        ctx.warn("odd_proportion", "UL 142 asks for a length between one and six times the diameter.")
    _, _, nominal, smallest = fits[0]
    brace = v["head"] == "flat_unflanged" or (v["head"] == "flat_flanged" and inches > 72.0 * (1.0 + 1e-9))
    pressure = WATER * v["specific_gravity"] * GRAVITY * d / 1000.0
    surface = math.pi * d * length + math.pi / 2.0 * d**2
    result = {
        "nominal_thickness": nominal * INCH,
        "smallest_thickness": smallest * INCH,
        "volume": volume,
        "length_ratio": length / d,
        "brace_needed": 1.0 if brace else 0.0,
        "bottom_pressure": pressure,
        "hoop_stress": pressure * d / 2.0 / (smallest * INCH),
        "exposed_area": surface,
        "wetted_area": 0.75 * surface,
        "steel_mass": 7850.0 * surface * nominal * INCH / 1000.0,
    }
    if v["thickness"] is not None:
        result["utilization"] = 100.0 * smallest * INCH / v["thickness"]
        if v["thickness"] < smallest * INCH * (1.0 - 1e-9):
            ctx.warn("steel_too_thin", f"UL 142 asks for at least {smallest * INCH:.2f} mm of measured thickness.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Small horizontal steel tank to UL 142",
        version="1.0.0",
        summary="Steel thickness of a horizontal shop-built tank for flammable liquids above ground by UL 142, with its volume, proportions, bracing of flat heads, stress when full, wetted area for fire venting and mass.",
        keywords=(
            "UL 142 horizontal tank",
            "aboveground horizontal fuel tank thickness",
            "diesel tank steel gauge",
            "horizontal atmospheric tank",
            "卧式常压罐壁厚",
            "地上卧式油罐",
            "UL 142 卧式罐",
        ),
        inputs=(
            positive("diameter", "Diameter of the tank.", "m", "D"),
            positive("length", "Length of the tank.", "m", "L"),
            Param(
                "head",
                "Heads: flat with a flange, flat without a flange, or dished.",
                kind="choice",
                choices=("flat_flanged", "flat_unflanged", "dished"),
                default="flat_flanged",
                default_reason="usual shop-built tank",
            ),
            positive(
                "specific_gravity",
                "Specific gravity of the liquid.",
                None,
                "G",
                required=False,
                default=1.0,
                default_reason="water",
                hard_max=3.0,
            ),
            positive("thickness", "Measured thickness of the steel, for a check.", "mm", "t", required=False),
        ),
        outputs=(
            Output("nominal_thickness", "Nominal thickness of the steel.", "mm", "t_n"),
            Output("smallest_thickness", "Smallest measured thickness.", "mm", "t_min"),
            Output("volume", "Volume of the tank with flat heads.", "m**3", "V"),
            Output("length_ratio", "Length over diameter, from 1 to 6.", "1", "λ"),
            Output("brace_needed", "1 if the heads need a brace, 0 if not.", "1", "i"),
            Output("bottom_pressure", "Pressure of the liquid at the bottom, tank full.", "kPa", "p"),
            Output("hoop_stress", "Stress around the shell from this pressure.", "MPa", "σ"),
            Output("exposed_area", "Area of shell and heads.", "m**2", "A"),
            Output("wetted_area", "Area that counts for venting in a fire, 75 %.", "m**2", "A_w"),
            Output("steel_mass", "Mass of shell and heads.", "kg", "m"),
            Output("utilization", "Smallest thickness over measured thickness.", "percent", "η"),
        ),
        formulas=(
            "V = π/4·D²·L, λ = L/D",
            "t_n (t_min) = 2.67 (2.36) mm up to 550 gal and 48 in, 3.43 (3.12) mm up to 1100 gal and 64 in, 4.55 (4.24) mm up to 9000 gal and 76 in, 6.35 (6.10) mm up to 35,000 gal and 144 in, 9.53 (9.27) mm up to 50,000 gal and 144 in",
            "p = G·1000·g·D, σ = p·D/(2·t_min)",
            "A = π·D·L + π/2·D², A_w = 0.75·A, m = ρ·A·t_n, ρ = 7850 kg/m³",
            "η = t_min/t",
        ),
        assumptions=(
            "The heads are as thick as the shell and are counted as flat.",
            "The tank is open to the air through its vent. The stress is a check on the size of the numbers, not a rule of UL 142.",
        ),
        limitations=(
            UL142_EDITION,
            "UL 142 allows up to 10 % more volume and 5 % more diameter for plates of 7 gage or more. This is not used here.",
            "Heads of 5/16 in (7.9 mm) or more with a flange need no brace, also above 72 in.",
            "Saddles, ring stiffeners and the bending between them are not covered, see mechanical/V-6001.",
            "Every tank needs a vent for filling and a larger one for fire.",
        ),
        sources=(
            ul142(
                "paragraphs 12 to 23 and 35, Tables I and II",
                "Thickness by volume and diameter, proportions, bracing and wetted area.",
            ),
        ),
        related=("mechanical/T-9003", "mechanical/T-9002", "mechanical/V-1012", "mechanical/V-6001"),
        formula=_formula,
    )
)
