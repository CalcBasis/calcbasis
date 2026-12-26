"""mechanical/Y-5111 — deflection and crowning of a press brake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BEAM, CROWNING, part_load_sag, scope_error

CALC_ID = "mechanical/Y-5111"


def _formula(v, ctx):
    length = v["bend_length"]
    if length > min(v["ram_span"], v["bed_span"]) * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the bend is longer than the distance of the supports.", "Shorten the bend.")
    line = 1000.0 * v["force"] / length  # N/mm

    def sag(part):
        stiffness = 1000.0 * v["elastic_modulus"] * v[f"{part}_inertia"] * 1.0e4
        shear = 1000.0 * v["shear_modulus"] * v[f"{part}_shear_area"] * 100.0 / 1.2
        return part_load_sag(line, length, v[f"{part}_span"], stiffness, shear)

    ram, bed = sag("ram"), sag("bed")
    out = {"ram_deflection": ram, "bed_deflection": bed, "crowning": ram + bed, "load_per_metre": line}
    if v["die_opening"] is not None:
        half = v["die_opening"] / 2.0
        depth = half * math.tan(math.radians(180.0 - v["bend_angle"]) / 2.0)
        if ram + bed >= depth:
            raise scope_error(CALC_ID, "the deflection is deeper than the bend.", "Check force and stiffness.")
        out["angle_error"] = 180.0 - v["bend_angle"] - 2.0 * math.degrees(math.atan((depth - ram - bed) / half))
        if out["angle_error"] > 1.0:
            ctx.warn("crowning_needed", "Without crowning the angle in the middle is off by more than 1°.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and crowning of a press brake",
        version="1.0.0",
        summary="How much the ram and the bed of a press brake bend between the middle and the ends of a part, the crowning that makes up for it, and the error of the bend angle in the middle without crowning.",
        keywords=(
            "press brake",
            "crowning",
            "ram deflection",
            "bed deflection",
            "bend angle error",
            "折弯机",
            "挠度补偿",
            "滑块挠度",
            "工作台补偿",
        ),
        inputs=(
            Param("force", "Bending force.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bend_length",
                "Length of the bend, centred on the machine.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ram_span",
                "Distance between the cylinders.",
                unit="mm",
                symbol="L_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ram_inertia",
                "Second moment of area of the ram.",
                unit="cm**4",
                symbol="I_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ram_shear_area",
                "Shear area of the ram, about height times thickness of the plate.",
                unit="cm**2",
                symbol="A_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_span",
                "Distance between the supports of the bed.",
                unit="mm",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_inertia",
                "Second moment of area of the bed.",
                unit="cm**4",
                symbol="I_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_shear_area",
                "Shear area of the bed.",
                unit="cm**2",
                symbol="A_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="GPa",
                symbol="G",
                required=False,
                default=79.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "die_opening",
                "Opening of the die, for the angle error.",
                unit="mm",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Angle between the flanges under load.",
                unit="deg",
                symbol="θ",
                required=False,
                default=90.0,
                default_reason="a square bend",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=179.0,
            ),
        ),
        outputs=(
            Output("ram_deflection", "Deflection of the ram between middle and end of the part.", "mm", "δ_r"),
            Output("bed_deflection", "Deflection of the bed between middle and end of the part.", "mm", "δ_b"),
            Output("crowning", "Crowning needed in the middle.", "mm", "δ"),
            Output("angle_error", "How much more the middle stays open than the ends without crowning.", "deg", "Δθ"),
            Output("load_per_metre", "Force per metre of bend.", "kN/m", "q"),
        ),
        formulas=(
            "δ = q·b³·(12·L − 7·b)/(384·E·I) + 1.2·q·b²/(8·G·A)",
            "tan((180° − θ)/2) = 2·y/V",
        ),
        assumptions=(
            "Even force along the bend; the ram hangs at the cylinders and the bed rests at its ends.",
            "Air bending with a sharp corner, so that the depth sets the angle.",
        ),
        limitations=(
            "Bends beside the middle of the machine need a different crowning curve.",
            "Holes and slots in the plates lower the stiffness; best check the result against a measured deflection.",
        ),
        sources=(
            BEAM,
            CROWNING,
        ),
        related=(
            "mechanical/Y-5101",
            "mechanical/Y-5110",
            "mechanical/Y-5108",
        ),
        formula=_formula,
    )
)
