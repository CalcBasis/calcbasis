"""mechanical/Q-4208 — flow and effort of a hand pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HYDROSTATICS, LEVER, G, circle, scope_error

CALC_ID = "mechanical/Q-4208"


def _formula(v, ctx):
    area, weight = circle(v["bore"]), v["density"] * G
    lever = v["lever_ratio"] * v["lever_efficiency"]
    rods = v["rod_mass"] * G
    rod = weight * (v["lift"] + v["friction_head"]) * area + rods
    hand = rod / lever
    travel, rate = v["lever_ratio"] * v["piston_stroke"] / 1000.0, v["stroke_rate"] / 60.0
    flow = area * v["piston_stroke"] / 1000.0 * rate * v["volumetric_efficiency"]
    given, useful = hand * travel * rate, weight * flow * v["lift"]
    out = {
        "flow": 60000.0 * flow,
        "rod_force": rod,
        "handle_force": hand,
        "handle_travel": 1000.0 * travel,
        "human_power": given,
        "useful_power": useful,
        "efficiency": useful / given,
    }
    if travel > 1.2:
        ctx.warn("long_travel", "The hand would travel more than 1.2 m per stroke: shorten the stroke or the lever.")
    if v["allowed_force"] is not None:
        left = v["allowed_force"] * lever - rods
        if left <= weight * v["friction_head"] * area:
            raise scope_error(
                CALC_ID, "the allowed force does not even lift the rods.", "Use a longer lever or balance the rods."
            )
        out["largest_lift"] = left / (weight * area) - v["friction_head"]
        if hand > v["allowed_force"] * (1.0 + 1e-12):
            ctx.warn("too_heavy", "The handle asks for more force than allowed: take a smaller bore or a longer lever.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow and effort of a hand pump",
        version="1.0.0",
        summary="Flow, force at the handle and power that a person must give to a piston hand pump, from the bore, the stroke, the lift, the lever and the weight of the rods, with the depth that a given force allows.",
        keywords=(
            "hand pump",
            "borehole hand pump",
            "handle force",
            "manual water pump",
            "手压泵",
            "手动泵",
            "手摇泵",
            "手柄力",
            "人力抽水",
        ),
        inputs=(
            Param("bore", "Bore of the cylinder.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "piston_stroke", "Stroke of the piston.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stroke_rate",
                "Double strokes per minute.",
                unit="1/min",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "lift",
                "Height from the water level to the spout.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_head",
                "Head lost in the pipe and the valves.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="short wide pipe",
                hard_min=0.0,
            ),
            Param(
                "volumetric_efficiency",
                "Flow over the volume that the piston sweeps.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="tight valves",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "lever_ratio",
                "Length of the handle over that of the pump side, from the pivot.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="direct pull",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lever_efficiency",
                "Efficiency of the lever and the seals.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="friction neglected",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "rod_mass",
                "Mass of rods and piston that is not balanced by the handle.",
                unit="kg",
                symbol="m_r",
                required=False,
                default=0.0,
                default_reason="balanced",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_force",
                "Force that the user can give.",
                unit="N",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow", "Flow.", "L/min", "Q"),
            Output("rod_force", "Force in the rod on the working stroke.", "N", "F_r"),
            Output("handle_force", "Force at the handle.", "N", "F_h"),
            Output("handle_travel", "Way of the hand per stroke.", "mm", "s_h"),
            Output("human_power", "Mean power that the user gives.", "W", "P"),
            Output("useful_power", "Power in the lifted water.", "W", "P_h"),
            Output("efficiency", "Useful power over that of the user.", "1", "η"),
            Output("largest_lift", "Greatest lift with the allowed force.", "m", "H_z"),
        ),
        formulas=(
            "Q = π/4·d²·s·n·η_v",
            "F_r = ρ·g·(H + h_f)·π/4·d² + m_r·g, F_h = F_r/(i·η_m)",
            "P = F_h·i·s·n, P_h = ρ·g·Q·H",
        ),
        assumptions=(
            "Water is lifted on one of the two strokes and the return stroke is free.",
            "Acceleration of water and rods is small at hand speed.",
        ),
        limitations=(
            "A suction pump above the water lifts at most about 7 m; deeper wells need the cylinder below the water.",
            "What a person can give for long, often some 50 to 75 W, depends on the person.",
        ),
        sources=(
            LEVER,
            HYDROSTATICS,
        ),
        related=(
            "mechanical/F-2017",
            "mechanical/Q-4001",
            "mechanical/P-337",
        ),
        formula=_formula,
    )
)
