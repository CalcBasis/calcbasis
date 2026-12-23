"""mechanical/T-9003 — small vertical shop-built tank (UL 142)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, WATER, plan_area, positive
from ._yard import FOOT, GALLON, INCH, UL142_EDITION, ul142

CALC_ID = "mechanical/T-9003"
# Nominal and smallest measured thickness in inches (Table I).
GAGE12, GAGE10, GAGE7, QUARTER = (0.105, 0.093), (0.135, 0.123), (0.179, 0.167), (0.250, 0.240)


def _formula(v, ctx):
    d, h = v["diameter"], v["shell_height"]
    if h > 35.0 * FOOT * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: UL 142 covers vertical tanks with a shell of at most 35 ft (10.67 m).",
            hint="Use API 650, for example mechanical/T-2001, for higher tanks.",
        )
    if d < h / 4.0 * (1.0 - 1e-9):
        ctx.warn("tank_too_slender", "UL 142 asks for a diameter of at least one quarter of the height.")
    volume = plan_area(d) * h
    small = volume / GALLON <= 1100.0 * (1.0 + 1e-9)
    bottom, top = (GAGE12, GAGE12) if small else (QUARTER, GAGE10)
    upper = GAGE12 if small else GAGE7
    tall = h > 25.0 * FOOT * (1.0 + 1e-9)
    lower = QUARTER if tall else upper
    rise = v["roof_rise"] / d * 2.0
    light = v["roof_thickness"] is None or v["roof_thickness"] < GAGE7[1] * INCH * (1.0 - 1e-9)
    least = 1.0 / 6.0 if light else 1.0 / 12.0
    if not least * (1.0 - 1e-6) <= rise <= (1.0 + 1e-6) / 6.0:
        ctx.warn(
            "roof_slope",
            "A cone roof of thin steel needs a rise of 2 in 12, one of 7 gage or more between 1 and 2 in 12.",
        )
    pressure = WATER * v["specific_gravity"] * GRAVITY * h / 1000.0
    weak = d >= 10.0 * FOOT * (1.0 - 1e-9) and 1.5 / 12.0 * (1.0 - 1e-6) <= rise <= (1.0 + 1e-6) / 6.0
    shell = math.pi * d
    slant = math.pi * d / 2.0 * math.hypot(d / 2.0, v["roof_rise"])
    low_part = max(h - 25.0 * FOOT, 0.0) if tall else 0.0
    return {
        "lower_shell": lower[0] * INCH,
        "upper_shell": upper[0] * INCH,
        "thick_shell_height": low_part,
        "bottom_thickness": bottom[0] * INCH,
        "roof_thickness_needed": top[0] * INCH,
        "smallest_lower_shell": lower[1] * INCH,
        "volume": volume,
        "roof_slope": rise,
        "bottom_pressure": pressure,
        "hoop_stress": pressure * d / 2.0 / (lower[1] * INCH),
        "wetted_area": shell * min(h, 30.0 * FOOT),
        "steel_mass": 0.00785
        * INCH
        * (shell * (low_part * lower[0] + (h - low_part) * upper[0]) + plan_area(d) * bottom[0] + slant * top[0]),
        "weak_joint_possible": 1.0 if weak else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Small vertical steel tank to UL 142",
        version="1.0.0",
        summary="Steel thickness of shell, bottom and cone roof of a vertical shop-built tank for flammable liquids by UL 142, with its volume, roof slope, stress when full, wetted area for fire venting and mass.",
        keywords=(
            "UL 142 vertical tank",
            "small vertical fuel tank thickness",
            "shop-fabricated vertical tank",
            "vertical oil tank steel gauge",
            "小型立式储罐",
            "立式柴油罐壁厚",
            "UL 142 立式罐",
        ),
        inputs=(
            positive("diameter", "Diameter of the tank.", "m", "D"),
            positive("shell_height", "Height of the shell.", "m", "H"),
            positive("roof_rise", "Height of the cone roof.", "m", "h_r"),
            positive(
                "roof_thickness",
                "Thickness of the roof plate, if it is thicker than needed.",
                "mm",
                "t_r",
                required=False,
            ),
            Param(
                "specific_gravity",
                "Specific gravity of the liquid.",
                symbol="G",
                default=1.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("lower_shell", "Nominal thickness of the shell at the bottom.", "mm", "t_1"),
            Output("upper_shell", "Nominal thickness of the shell above.", "mm", "t_2"),
            Output("thick_shell_height", "Height of the thicker lower part.", "m", "h_1"),
            Output("bottom_thickness", "Nominal thickness of the bottom.", "mm", "t_b"),
            Output("roof_thickness_needed", "Nominal thickness of the roof.", "mm", "t_t"),
            Output("smallest_lower_shell", "Smallest measured thickness of the shell at the bottom.", "mm", "t_min"),
            Output("volume", "Volume of the shell.", "m**3", "V"),
            Output("roof_slope", "Rise of the roof over its run.", "1", "s"),
            Output("bottom_pressure", "Pressure of the liquid at the bottom, tank full.", "kPa", "p"),
            Output("hoop_stress", "Stress around the shell from this pressure.", "MPa", "σ"),
            Output("wetted_area", "Area that counts for venting in a fire.", "m**2", "A_w"),
            Output("steel_mass", "Mass of shell, bottom and roof.", "t", "m"),
            Output("weak_joint_possible", "1 if diameter and slope allow a weak roof joint.", "1", "i"),
        ),
        formulas=(
            "V = π/4·D²·H; up to 1100 gal (4.16 m³): t_1 = t_2 = t_b = t_t = 2.67 mm",
            "above: t_2 = 4.55 mm, t_b = 6.35 mm, t_t = 3.43 mm, t_1 = t_2; for H > 25 ft: t_1 = 6.35 mm over h_1 = H − 25 ft",
            "s = 2·h_r/D = 1/6 for a roof below 7 gage, 1/12 to 1/6 for a thicker roof",
            "p = G·1000·g·H, σ = p·D/(2·t_min), A_w = π·D·min(H, 30 ft)",
            "m = ρ·[π·D·(h_1·t_1 + (H − h_1)·t_2) + π/4·D²·t_b + π·D/2·√(D²/4 + h_r²)·t_t], ρ = 7850 kg/m³",
        ),
        assumptions=(
            "The tank is open to the air through its vent and stands flat on the ground.",
            "The stress is a check on the size of the numbers, not a rule of UL 142.",
        ),
        limitations=(
            UL142_EDITION,
            "In the copy that was read, the largest roof slope of 2 in 12 was written in by hand. It agrees with the smallest rise in the same paragraph.",
            "A weak roof joint has more conditions: a small outer weld, a light top angle and no roof plate fixed to the frame.",
            "Wind, earthquake and anchors are not covered. A tank of this kind is light when empty.",
        ),
        sources=(
            ul142(
                "paragraphs 46 to 62, Tables I and XII",
                "Proportions, thickness by volume and height, roof slope, wetted area and weak joint.",
            ),
        ),
        related=("mechanical/T-9001", "mechanical/T-2005", "mechanical/T-5101"),
        formula=_formula,
    )
)
