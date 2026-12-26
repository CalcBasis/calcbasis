"""mechanical/Y-5201 — blank diameter of a drawn cup."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AREA, BASRA_CUP, scope_error

CALC_ID = "mechanical/Y-5201"


def _formula(v, ctx):
    thick, mean = v["thickness"], v["inside_diameter"] + v["thickness"]
    # a sharp corner is measured along the middle lines of bottom and wall
    rho = v["bottom_radius"] + 0.5 * thick if v["bottom_radius"] > 0.0 else 0.0
    flat = mean - 2.0 * rho
    if flat < 0.0:
        raise scope_error(CALC_ID, "the bottom radius is larger than half the cup.", "Use a smaller radius.")
    area = math.pi * flat**2 / 4.0 + 2.0 * math.pi * rho * (math.pi * flat / 4.0 + rho)
    wall = v["height"] - 0.5 * thick - rho
    if v["flange_diameter"] is None:
        if v["flange_radius"] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: a flange radius needs a flange.", hint="Add flange_diameter.")
        wall += v["trim_height"]
    else:
        given = v["flange_radius"] or 0.0
        upper = given + 0.5 * thick if given > 0.0 else 0.0
        inner, outer = mean + 2.0 * upper, v["flange_diameter"]
        if outer < inner:
            raise scope_error(CALC_ID, "the flange ends inside its own radius.", "Use a larger flange or less radius.")
        wall -= 0.5 * thick + upper
        area += 2.0 * math.pi * upper * (math.pi * inner / 4.0 - upper)
        area += math.pi / 4.0 * ((outer + 2.0 * v["trim_height"]) ** 2 - inner**2)
    if wall < 0.0:
        raise scope_error(CALC_ID, "the cup is lower than its radii.", "Check height and radii.")
    area += math.pi * mean * wall
    blank = math.sqrt(4.0 * area / math.pi)
    ratio = blank / mean
    if ratio > 2.0:
        ctx.warn("several_draws", "The blank is more than twice the cup: one draw is usually not enough.")
    return {
        "blank_diameter": blank,
        "surface": area / 100.0,
        "mean_diameter": mean,
        "draw_ratio": ratio,
        "relative_thickness": 100.0 * thick / blank,
        "blank_mass_volume": area * thick / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Blank diameter of a drawn cup",
        version="1.0.0",
        summary="Diameter of the round blank for a cylindrical cup with a rounded bottom edge and, if wanted, a flange with its own radius, from equal surface of the middle line, with trim allowance.",
        keywords=(
            "blank diameter",
            "deep drawing",
            "drawn cup",
            "cup blank",
            "毛坯直径",
            "拉深件",
            "拉深毛坯",
            "落料直径",
        ),
        inputs=(
            Param(
                "inside_diameter",
                "Inside diameter of the cup.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Outside height from the bottom to the rim, or to the top of the flange.",
                unit="mm",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bottom_radius",
                "Inside radius between bottom and wall.",
                unit="mm",
                symbol="r_p",
                required=False,
                default=0.0,
                default_reason="sharp corner",
                hard_min=0.0,
            ),
            Param(
                "flange_diameter",
                "Outside diameter of the flange; leave out for a cup without flange.",
                unit="mm",
                symbol="d_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_radius",
                "Radius between wall and flange, on the side of the die.",
                unit="mm",
                symbol="r_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "trim_height",
                "Extra height, or extra flange width, that is trimmed off after drawing.",
                unit="mm",
                symbol="δ",
                required=False,
                default=0.0,
                default_reason="no trimming",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("blank_diameter", "Diameter of the blank.", "mm", "D"),
            Output("surface", "Surface of the middle line with trim allowance.", "cm**2", "A"),
            Output("mean_diameter", "Diameter of the wall at the middle of the sheet.", "mm", "d_m"),
            Output("draw_ratio", "Blank diameter over mean wall diameter, as if drawn in one step.", "1", "β"),
            Output("relative_thickness", "Thickness over blank diameter.", "percent", "t_r"),
            Output("blank_mass_volume", "Volume of the blank.", "cm**3", "V"),
        ),
        formulas=(
            "D = √(4·A/π)",
            "A = π·c²/4 + 2·π·(π/2·c/2 + ρ)·ρ + π·d_m·s (cup without flange, sharp corner: c = d_m, ρ = 0)",
            "d_m = d_i + t, ρ = r_p + t/2, c = d_m − 2·ρ",
        ),
        assumptions=(
            "The thickness does not change, so the surface of the middle line is kept.",
            "Bottom and flange are flat and the wall is a cylinder.",
        ),
        limitations=(
            "In real cups the wall is stretched near the bottom and thickened at the rim; the height comes out a few percent different.",
            "Ears of anisotropic sheet need trim allowance.",
            "Dished heads of vessels are in mechanical/V-2113.",
        ),
        sources=(
            AREA,
            BASRA_CUP,
        ),
        related=(
            "mechanical/Y-5206",
            "mechanical/Y-5203",
            "mechanical/Y-5209",
            "mechanical/V-2113",
        ),
        formula=_formula,
    )
)
