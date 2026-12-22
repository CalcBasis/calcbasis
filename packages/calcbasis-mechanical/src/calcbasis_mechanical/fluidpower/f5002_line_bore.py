"""mechanical/F-5002 — bore of a hydraulic line from flow and velocity."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MECHANICS
from ._lines import LINE_FLOW, MACHINE_DESIGN_VELOCITY, NPTEL_LINES, velocity_of
from ._oil import positive

CALC_ID = "mechanical/F-5002"


def _formula(v, ctx):
    allowed = v["allowed_velocity"]
    out = {"required_bore": math.sqrt(4.0 * v["flow"] / 6e4 / (math.pi * allowed)) * 1000.0}
    if v["chosen_bore"] is not None:
        real = velocity_of(v["flow"], v["chosen_bore"])
        out["velocity_in_chosen_bore"] = real
        if real > allowed * (1.0 + 1e-9):
            ctx.warn(
                "velocity_above_limit",
                f"In the chosen bore the oil flows at {real:.2f} m/s, above the {allowed:g} m/s wanted.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic line bore from flow and velocity",
        version="1.0.0",
        summary=(
            "Smallest inside diameter of a hydraulic pipe, tube or hose for a flow at the velocity you allow in a "
            "suction, return or pressure line, and the velocity in the size you choose."
        ),
        keywords=(
            "hydraulic line size",
            "hose size",
            "tube inside diameter",
            "flow velocity",
            "suction line",
            "return line",
            "pressure line",
            "油管内径",
            "软管通径",
            "推荐流速",
            "吸油管",
            "回油管",
            "压力管路",
        ),
        inputs=(
            LINE_FLOW,
            positive(
                "allowed_velocity",
                "Highest velocity wanted. Published starting points: 1.2 m/s (NPTEL) to 1.5 m/s in suction lines, "
                "4.6 m/s in return lines, 3.5 m/s (NPTEL) to 9 m/s in pressure lines (Machine Design).",
                "m/s",
                "v",
                soft_max=10.0,
                range_reason="published guides stay below about 9 m/s even in pressure lines",
            ),
            positive(
                "chosen_bore", "Inside diameter of the size you choose, to check it.", "mm", "d_c", required=False
            ),
        ),
        outputs=(
            Output("required_bore", "Smallest inside diameter.", "mm", "d"),
            Output("velocity_in_chosen_bore", "Velocity in the chosen size.", "m/s", "v_c"),
        ),
        formulas=("d = √(4·Q/(π·v))", "v_c = 4·Q/(π·d_c²)"),
        assumptions=("The line runs full and the velocity is the mean over the bore.",),
        limitations=(
            "The velocity is a guide only; check the pressure drop with mechanical/F-5003 and a suction line with "
            "mechanical/F-2007.",
            "The size of a hose or tube in its name is not always its inside diameter.",
        ),
        sources=(MECHANICS, NPTEL_LINES, MACHINE_DESIGN_VELOCITY),
        related=("mechanical/F-5003", "mechanical/F-2007", "mechanical/F-3004"),
        formula=_formula,
    )
)
