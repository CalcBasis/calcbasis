"""mechanical/Y-5309 — stretch forming over a block: force and springback."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STRETCH_BEND, scope_error

CALC_ID = "mechanical/Y-5309"


def _formula(v, ctx):
    sheet, power, middle = v["thickness"], v["hardening_exponent"], v["mean_strain"]
    radius = v["block_radius"] + sheet / 2.0
    edge = sheet / (2.0 * radius)
    if middle <= edge:
        raise scope_error(
            CALC_ID,
            "the inner face would not be stretched.",
            f"Give a mean strain above {edge:.3g}, or a larger radius.",
        )
    strength, modulus = v["strength_coefficient"], 1000.0 * v["elastic_modulus"]

    def across(f):
        """Simpson's rule over the thickness."""
        steps = 100
        ys = [sheet * (i / steps - 0.5) for i in range(steps + 1)]
        values = [f(y) for y in ys]
        return (values[0] + values[-1] + 4.0 * sum(values[1:-1:2]) + 2.0 * sum(values[2:-1:2])) * sheet / steps / 3.0

    pull = across(lambda y: strength * (middle + y / radius) ** power)
    # the mean stress has no moment about the middle; leaving it out keeps the small difference exact
    base = strength * middle**power
    moment = across(lambda y: base * math.expm1(power * math.log1p(y / (radius * middle))) * y)
    stiffness = modulus * sheet**3 / 12.0

    def ratio(m):
        return 1.0 / (1.0 - m * radius / stiffness)

    plain = strength / radius**power * (sheet / 2.0) ** (power + 2.0) * 2.0 / (power + 2.0)
    if moment * radius >= stiffness or plain * radius >= stiffness:
        raise scope_error(CALC_ID, "the sheet would spring back flat.", "The bend is elastic; use a smaller radius.")
    if middle > power > 0.0:
        ctx.warn("necking", "The strain is above the hardening exponent: the sheet starts to neck.")
    crown = pull * v["width"] / 1000.0
    return {
        "crown_force": crown,
        "grip_force": crown * math.exp(v["friction"] * math.radians(v["wrap_angle"])),
        "inner_strain": middle - edge,
        "outer_strain": middle + edge,
        "springback_ratio": ratio(moment),
        "final_radius": ratio(moment) * radius - sheet / 2.0,
        "unstretched_ratio": ratio(plain),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stretch forming over a block: force and springback",
        version="1.0.0",
        summary="Pull at the grips to stretch a sheet or bar over a form block, strains at the inner and outer face, and the radius after unloading for a metal that hardens with a power law.",
        keywords=(
            "stretch forming",
            "stretch bending",
            "springback",
            "form block",
            "power law",
            "拉形",
            "拉弯",
            "回弹",
            "贴模",
            "蒙皮拉伸",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the sheet.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "block_radius",
                "Radius of the form block.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wrap_angle",
                "Angle over which the sheet lies on half of the block, from the crown to the edge.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param("friction", "Friction coefficient on the block.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "mean_strain",
                "True strain in the middle of the thickness at the crown.",
                symbol="ε_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient K of the flow curve.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent", "Hardening exponent n of the flow curve.", symbol="n", hard_min=0.0, hard_max=1.0
            ),
            Param("elastic_modulus", "Elastic modulus.", unit="GPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("crown_force", "Pull in the sheet at the crown.", "kN", "F_0"),
            Output("grip_force", "Pull at the grips.", "kN", "F_g"),
            Output("inner_strain", "Strain at the inner face.", "1", "ε_i"),
            Output("outer_strain", "Strain at the outer face.", "1", "ε_o"),
            Output("springback_ratio", "Radius after unloading over radius under load, at mid thickness.", "1", "k_s"),
            Output("final_radius", "Inner radius after unloading.", "mm", "R_f"),
            Output("unstretched_ratio", "The same ratio for bending without pull.", "1", "k_b"),
        ),
        formulas=(
            "ε(y) = ε_m + y/(R + t/2), σ = K·εⁿ",
            "F_0 = w·∫σ·dy, M = w·∫σ·y·dy",
            "F_g = F_0·exp(μ·φ)",
            "1/R_f' = 1/R' − 12·M/(E·w·t³)",
        ),
        assumptions=(
            "The whole thickness is stretched into the plastic range, so every layer follows the same flow curve.",
            "Narrow strip: the stress across the width is zero. For a wide sheet use the flow curve and modulus of plane strain.",
        ),
        limitations=(
            "The strain falls from the grips to the crown by friction; the crown is the part that is stretched least.",
            "The strains are taken as if the curve had no elastic part, so mean strains below about 0.5 % are not reliable.",
        ),
        sources=(STRETCH_BEND,),
        related=(
            "mechanical/Y-5108",
            "mechanical/Y-5404",
            "mechanical/Y-5402",
        ),
        formula=_formula,
    )
)
