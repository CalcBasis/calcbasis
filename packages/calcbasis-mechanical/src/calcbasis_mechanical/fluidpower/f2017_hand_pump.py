"""mechanical/F-2017 — pressure, load and strokes of a hydraulic hand pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, efficiency
from ._companion import ESPOSITO_POWER
from ._oil import positive

CALC_ID = "mechanical/F-2017"


def _formula(v, ctx):
    pump = math.pi * v["pump_diameter"] ** 2 / 400.0  # cm²
    p = v["hand_force"] * v["lever_ratio"] * v["efficiency"] / pump / 10.0  # bar
    per_stroke = pump * v["pump_stroke"] / 10.0  # cm³
    out = {"pressure": p, "volume_per_stroke": per_stroke}
    if v["cylinder_diameter"] is not None:
        area = math.pi * v["cylinder_diameter"] ** 2 / 400.0
        out["load_force"] = p * area / 100.0
        out["lift_per_stroke"] = 10.0 * per_stroke / area
        if v["load_stroke"] is not None:
            out["strokes"] = v["load_stroke"] / out["lift_per_stroke"]
    elif v["load_stroke"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the number of strokes needs the diameter of the load cylinder.",
            hint="Give cylinder_diameter together with load_stroke.",
        )
    if v["hand_force"] > 400.0:
        ctx.warn(
            "hand_force_high",
            f"A hand force of {v['hand_force']:.0f} N is hard to keep up. Use a longer lever or a smaller piston.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hand pump: pressure, lifting force and number of strokes",
        version="1.0.0",
        summary=(
            "Pressure that a hand pump builds up from the force on its lever, the force of the cylinder it feeds, and "
            "the number of strokes for a given lift, for jacks, pullers and emergency hand pumps."
        ),
        keywords=(
            "hand pump",
            "hydraulic jack",
            "lever force",
            "handle force",
            "pump strokes",
            "bottle jack",
            "emergency hand pump",
            "手动泵",
            "千斤顶",
            "手柄力",
            "手动液压泵",
            "泵送次数",
        ),
        inputs=(
            positive("hand_force", "Force of the hand on the lever.", "N", "F_h"),
            Param(
                "lever_ratio",
                "Lever arm of the hand over the lever arm of the piston, both measured from the pivot.",
                symbol="i",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1.0,
                soft_max=50.0,
                range_reason="hand pumps usually have ratios of about 5 to 25",
            ),
            positive("pump_diameter", "Diameter of the pump piston.", "mm", "d"),
            positive("pump_stroke", "Stroke of the pump piston.", "mm", "s"),
            efficiency(
                "efficiency",
                "Efficiency of lever and seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out",
            ),
            positive("cylinder_diameter", "Piston diameter of the load cylinder.", "mm", "D", required=False),
            positive("load_stroke", "Distance to move the load.", "mm", "H", required=False),
        ),
        outputs=(
            Output("pressure", "Pressure the hand force reaches.", "bar", "p"),
            Output("load_force", "Force of the load cylinder.", "kN", "F"),
            Output("strokes", "Pump strokes for the wanted distance.", "1", "N"),
            Output("volume_per_stroke", "Oil delivered with one stroke.", "cm**3", "V_s"),
            Output("lift_per_stroke", "Movement of the load with one stroke.", "mm", "h"),
        ),
        formulas=(
            "p = F_h·i·η/(π·d²/4)",
            "V_s = π·d²/4·s",
            "F = p·π·D²/4",
            "h = s·(d/D)²",
            "N = H/h",
        ),
        assumptions=("The pump delivers in one direction of the lever only.", "No oil leaks back."),
        limitations=(
            "The first strokes only take up slack and compress the oil; count some more.",
            "The pressure must stay below the rating of the pump, the hose and the cylinder; a relief valve is needed.",
        ),
        sources=(ESPOSITO_POWER, MECHANICS),
        related=("mechanical/F-3002", "mechanical/F-3013", "mechanical/F-1203"),
        formula=_formula,
    )
)
