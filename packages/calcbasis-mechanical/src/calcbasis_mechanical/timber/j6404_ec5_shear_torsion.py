"""mechanical/J-6404 — timber beam in shear and torsion (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, F_VD, en1995, missing, torsion_modulus

CALC_ID = "mechanical/J-6404"


def _formula(v, ctx):
    width, cracks = v["width"], v["crack_factor"]
    if v["shear_force"] == 0.0 and v["torque"] == 0.0:
        raise missing(CALC_ID, "both actions are zero.", "Give shear_force, torque or both.")
    if v["section"] == "circle":
        shear_area = 0.75 * cracks * math.pi * width**2 / 4.0
        modulus, shape = math.pi * width**3 / 16.0, 1.2
    else:
        if v["depth"] is None:
            raise missing(CALC_ID, "a rectangle needs depth.", "Give the depth of the section.")
        long, short = max(width, v["depth"]), min(width, v["depth"])
        shear_area = cracks * width * v["depth"] / 1.5
        modulus, shape = torsion_modulus(long, short) * long * short**2, min(1.0 + 0.15 * long / short, 2.0)
    shear, torsion = 1000.0 * v["shear_force"] / shear_area, 1e6 * v["torque"] / modulus
    use = max(shear, torsion / shape) / v["shear_strength"]
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The shear stress is above the design strength.")
    if shear > 0.0 and torsion > 0.0:
        ctx.warn(
            "no_rule_for_both",
            "The code has no rule for shear and torsion together. The two are checked one by one; keep a margin.",
        )
    return {
        "utilization": use,
        "shear_stress": shear,
        "torsion_stress": torsion,
        "shape_factor": shape,
        "shear_capacity": v["shear_strength"] * shear_area / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam in shear and torsion (Eurocode 5)",
        version="1.0.0",
        summary="Shear stress of a rectangular or round timber member with the crack factor k_cr, and torsional stress with the shape factor k_shape.",
        keywords=(
            "shear",
            "torsion",
            "crack factor",
            "kcr",
            "kshape",
            "round timber",
            "木梁受剪",
            "受扭",
            "裂缝系数",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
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
                "shear_force",
                "Design shear force. A load on top of the beam within its depth from the support may be left out.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "torque",
                "Design torsional moment.",
                unit="kN*m",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            F_VD,
            Param(
                "crack_factor",
                "Share of the width that is free of cracks. The code recommends 0.67 for solid timber and glulam and 1.0 for LVL and boards.",
                symbol="k_cr",
                required=False,
                default=0.67,
                default_reason="solid timber or glulam",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("shear_stress", "Largest shear stress from the shear force.", "MPa", "τ_d"),
            Output("torsion_stress", "Largest shear stress from torsion.", "MPa", "τ_tor,d"),
            Output("shape_factor", "Factor k_shape.", "1", "k_shape"),
            Output("shear_capacity", "Largest design shear force on its own.", "kN", "V_Rd"),
        ),
        formulas=(
            "rectangle: τ_d = 1.5·V/(k_cr·b·h), circle: τ_d = 4·V/(3·k_cr·A)",
            "τ_tor,d = T/(α·h·b²) (rectangle, by theory), 16·T/(π·b³) (circle)",
            "k_shape = min(1 + 0.15·h/b, 2) (rectangle), 1.2 (circle)",
            "U = max(τ_d/f_v,d, τ_tor,d/(k_shape·f_v,d))",
        ),
        assumptions=("The crack factor lowers the width for the shear force and not for torsion.",),
        limitations=(
            EC5_SCOPE,
            "National Annexes often change the crack factor.",
            "A notch at the support needs mechanical/J-6410.",
            "Rolling shear in boards and glued webs is not covered.",
        ),
        sources=(en1995("6.1.7, 6.1.8", "Equations 6.13 to 6.15 and the crack factor."),),
        related=(
            "mechanical/J-6403",
            "mechanical/J-6410",
            "mechanical/J-5101",
            "mechanical/J-6401",
        ),
        formula=_formula,
    )
)
