"""mechanical/J-6102 — timber beam in shear (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing, scope_error

CALC_ID = "mechanical/J-6102"


def _formula(v, ctx):
    width = v["width"]
    if v["section"] == "circle":
        depth, area = width, 0.75 * math.pi * width**2 / 4.0
    else:
        if v["depth"] is None:
            raise missing(CALC_ID, "a rectangle needs depth.", "Give the depth of the section.")
        depth, area = v["depth"], width * v["depth"] / 1.5
    force = v["shear_force"]
    if v["uniform_load"] > 0.0:
        if v["span"] is None:
            raise missing(CALC_ID, "a uniform load needs span.", "Give the span of the beam.")
        arm = v["span"] / 2.0 - (depth / 1000.0 if v["load_on_top"] == "yes" else 0.0)
        if arm <= 0.0:
            raise scope_error(CALC_ID, "the span is below two depths.", "This is not a beam; see it as a block.")
        force += v["uniform_load"] * arm
    if force == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give shear_force, or uniform_load with span.")
    stress = 1000.0 * force / area
    use = stress / v["shear_strength"]
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The shear stress is above the design strength.")
    return {
        "utilization": use,
        "shear_stress": stress,
        "design_shear": force,
        "capacity": v["shear_strength"] * area / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam in shear (GB 50005)",
        version="1.0.0",
        summary="Shear stress of a rectangular or round timber beam, leaving out the uniform load within one depth of the support.",
        keywords=(
            "shear",
            "horizontal shear",
            "support",
            "木梁受剪",
            "顺纹抗剪",
            "剪力折减",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "section",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn or glued beam",
            ),
            Param(
                "width",
                "Width of the rectangle, or diameter of the circle.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the rectangle.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_force",
                "Design shear force that comes from other loads or that you reduced yourself.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="only the uniform load",
                hard_min=0.0,
            ),
            Param(
                "uniform_load",
                "Design uniform load on a simple beam.",
                unit="kN/m",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="the shear force is given",
                hard_min=0.0,
            ),
            Param(
                "span",
                "Clear span of the beam. Needed with a uniform load.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_on_top",
                "yes: the uniform load acts on the top face, so the part within one depth of the support does not count.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="the load rests on the beam",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("shear_stress", "Largest shear stress.", "MPa", "τ_v"),
            Output("design_shear", "Shear force that counts.", "kN", "V_d"),
            Output("capacity", "Largest design shear force.", "kN", "V_u"),
        ),
        formulas=(
            "V·S/(I·b) ≤ f_v: τ_v = 1.5·V_d/(b·h) (rectangle), 16·V_d/(3·π·b²) (circle)",
            "V_d = V + q·(l/2 - h), load on the top face",
        ),
        assumptions=("The beam carries its uniform load on two supports.",),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "With a notch at the support use mechanical/J-6103; there no load may be left out.",
            "A point load within one depth of the support may be left out too: leave it out of shear_force yourself.",
        ),
        sources=(gb50005("5.2.4, 5.2.5", "Equation 5.2.4 and the load near the support."),),
        related=(
            "mechanical/J-6101",
            "mechanical/J-6103",
            "mechanical/J-6007",
        ),
        formula=_formula,
    )
)
