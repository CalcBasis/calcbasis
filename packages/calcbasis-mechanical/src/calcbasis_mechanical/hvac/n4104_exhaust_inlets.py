"""mechanical/N-4104 — largest flow of a smoke inlet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, ZERO, missing, scope_error
from ._smoke import AMBIENT

CALC_ID = "mechanical/N-4104"


def _formula(v, ctx):
    a, b, rise = v["inlet_width"], v["inlet_height"], v["temperature_rise"]
    size = 2.0 * a * b / (a + b)
    factor = 0.5
    if v["position"] == "ceiling":
        if v["wall_distance"] is None:
            raise missing(CALC_ID, "the distance to the nearest wall is missing.", "Give wall_distance.")
        factor = 1.0 if v["wall_distance"] >= 2.0 * size else 0.5
    if rise < 15.0:
        ctx.warn("cold_smoke", "Smoke less than 15 K warmer than the air cannot be drawn off reliably (clause 4.6.8).")
    most = 3600.0 * 4.16 * factor * v["layer_depth"] ** 2.5 * math.sqrt(rise / (v["ambient_temperature"] + ZERO))
    out = {"inlet_flow": most, "equivalent_diameter": size, "position_factor": factor}
    flow = v["exhaust_flow"]
    if flow is not None:
        ratio = flow / most
        if ratio > 10000.0:
            raise scope_error(CALC_ID, "more than 10000 inlets would be needed.", "The smoke layer is too thin.")
        count = max(1, math.ceil(ratio - 1e-9))
        speed = flow / 3600.0 / count / (a * b)
        if speed > 10.0:
            ctx.warn("inlet_speed", "The speed in the inlets is above 10 m/s: take larger or more inlets.")
        out |= {"inlets": count, "flow_per_inlet": flow / count, "speed": speed}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Largest flow of a smoke exhaust inlet and number of inlets (GB 51251)",
        version="1.0.0",
        summary=(
            "Largest flow that one smoke inlet can take without drawing air through the smoke layer, from the "
            "depth and temperature of the layer and the place of the inlet, with the number of inlets and the "
            "speed in them, after clause 4.6.14 of GB 51251."
        ),
        keywords=(
            "plugholing",
            "maximum smoke inlet flow",
            "number of smoke exhaust inlets",
            "smoke vent spacing",
            "排烟口最大允许排烟量",
            "排烟口数量",
            "吸穿现象",
            "排烟口风速",
            "排烟口当量直径",
        ),
        inputs=(
            Param(
                "layer_depth",
                "Depth of the smoke below the lowest point of the inlet.",
                unit="m",
                symbol="d_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_rise",
                "Smoke layer above the air around it.",
                unit="delta_degC",
                symbol="Δt_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param("inlet_width", "Width of the inlet.", unit="m", symbol="a", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inlet_height",
                "Length of its other side; the same value for a round inlet.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "Whether the inlet sits in the ceiling (or a duct) or in a wall.",
                kind="choice",
                choices=("ceiling", "wall"),
                default="ceiling",
                default_reason="inlet away from walls",
            ),
            Param(
                "wall_distance",
                "Distance from the middle of the inlet to the nearest wall; needed in the ceiling.",
                unit="m",
                symbol="l_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exhaust_flow",
                "Exhaust flow of the smoke zone, for the number of inlets.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            AMBIENT,
        ),
        outputs=(
            Output("inlet_flow", "Largest flow of one inlet.", "m**3/h", "V_1"),
            Output("equivalent_diameter", "Equivalent diameter of the inlet.", "m", "D_e"),
            Output("position_factor", "Factor of the place.", "1", "γ"),
            Output("inlets", "Least number of inlets.", "1", "n_i"),
            Output("flow_per_inlet", "Flow of each of them.", "m**3/h", "V_i"),
            Output("speed", "Speed in each of them.", "m/s", "v_i"),
        ),
        formulas=(
            "V_1 = 3600·4.16·γ·d_b^(5/2)·(Δt_s/T_0)^(1/2)",
            "D_e = 2·a·b/(a + b)",
            "γ = 1 for l_w ≥ 2·D_e, or 0.5 nearer to a wall and in a wall",
            "n_i = V/V_1, rounded up",
            "V_i = V/n_i",
            "v_i = V_i/(3600·a·b)",
        ),
        assumptions=(
            "The inlets are far enough apart not to disturb each other.",
            "The free area of the inlet is its full area.",
        ),
        limitations=(
            "The number for the speed can be larger: the standard asks for at most 10 m/s in the inlets.",
            "No point of the zone may lie more than 30 m from the nearest inlet.",
            "A layer of less than 15 K cannot be drawn off reliably.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4102",
            "mechanical/N-4109",
            "mechanical/N-4101",
        ),
        formula=_formula,
    )
)
