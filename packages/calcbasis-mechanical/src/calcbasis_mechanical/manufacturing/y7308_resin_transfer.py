"""mechanical/Y-7308 — fill time in resin transfer moulding and infusion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DARCY, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-7308"


def _formula(v, ctx):
    distance, open_share = v["flow_length"] / 1000.0, 1.0 - v["fibre_volume"] / 100.0
    # time per square metre of the geometry factor
    scale = open_share * v["viscosity"] / 1000.0 / (v["permeability"] * 1e-12 * 1000.0 * v["pressure_difference"])
    if v["gate"] == "line":
        reject_unused(CALC_ID, v, ("gate_radius",), "a line gate")
        hole = 0.0
    else:
        need(CALC_ID, v, ("gate_radius",), "a round hole")
        hole = v["gate_radius"] / 1000.0
        if hole >= distance:
            raise scope_error(CALC_ID, "the hole is larger than the area to fill.", "Check the sizes.")

    def shape(x: float) -> float:
        if not hole:
            return 0.5 * x**2
        ratio = x / hole
        return hole**2 * (0.5 * ratio**2 * math.log(ratio) - 0.25 * (ratio**2 - 1.0))

    slope = distance if not hole else distance * math.log(distance / hole)
    time = scale * shape(distance)
    reach = 0.0
    if v["gel_time"] is not None:
        gel = 60.0 * v["gel_time"]
        if gel < time:
            ctx.warn("gels_too_early", "The resin gels before the part is full: use more gates or a flow mesh.")
        target = gel / scale
        if not hole:
            reach = math.sqrt(2.0 * target)
        else:
            low, high = hole, 2.0 * hole
            while shape(high) < target:
                high *= 2.0
            for _ in range(100):
                middle = 0.5 * (low + high)
                low, high = (middle, high) if shape(middle) < target else (low, middle)
            reach = 0.5 * (low + high)
    return {
        "fill_time": time / 60.0,
        "porosity": 100.0 * open_share,
        "front_speed": 60000.0 / (scale * slope),
        "time_use": time / (60.0 * v["gel_time"]) if v["gel_time"] else 0.0,
        "reach_at_gel": 1000.0 * reach,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fill time in resin transfer moulding and infusion",
        version="1.0.0",
        summary="Time to fill a fibre bed with resin from a line or from a round hole at constant pressure, the speed of the front at the end and the flow length reached before the resin gels.",
        keywords=(
            "resin transfer moulding",
            "RTM",
            "vacuum infusion",
            "Darcy",
            "permeability",
            "fill time",
            "树脂传递模塑",
            "真空导入",
            "渗透率",
            "充模时间",
            "达西定律",
        ),
        inputs=(
            Param(
                "gate", "Resin enters along a line or through a round hole.", kind="choice", choices=("line", "point")
            ),
            Param(
                "flow_length",
                "Distance to fill, from the line or from the centre of the hole.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gate_radius",
                "Radius of the hole.",
                unit="mm",
                symbol="r_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_difference",
                "Pressure that drives the resin.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity", "Viscosity of the resin.", unit="mPa*s", symbol="η", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "permeability",
                "Permeability of the fibre bed.",
                unit="um**2",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("fibre_volume", "Fibre volume fraction.", unit="percent", symbol="V_f", hard_min=0.0, hard_max=90.0),
            Param(
                "gel_time",
                "Time until the resin gels.",
                unit="min",
                symbol="t_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fill_time", "Fill time.", "min", "t"),
            Output("porosity", "Share of the volume open for the resin.", "percent", "ε_p"),
            Output("front_speed", "Speed of the front at the end.", "mm/min", "v"),
            Output("time_use", "Fill time over gel time; zero without one.", "1", "u"),
            Output("reach_at_gel", "Distance filled when the resin gels; zero without a gel time.", "mm", "L_g"),
        ),
        formulas=(
            "line: t = ε_p·η·L²/(2·K·Δp)",
            "hole: t = ε_p·η/(K·Δp)·(L²/2·ln(L/r_0) − (L² − r_0²)/4)",
            "ε_p = 1 − V_f",
        ),
        assumptions=(
            "The fibre bed has the same permeability in all directions of the plane and does not move.",
            "The pressure at the gate stays constant and the front is at the pressure of the vent.",
        ),
        limitations=(
            "In vacuum infusion the bed swells behind the front, so thickness and permeability change.",
            "Channels along the edges let the resin run ahead and can lock in air.",
            "Permeability changes strongly with the fibre volume; use a measured value for the same compaction.",
        ),
        sources=(DARCY,),
        related=("mechanical/Y-7307",),
        formula=_formula,
    )
)
