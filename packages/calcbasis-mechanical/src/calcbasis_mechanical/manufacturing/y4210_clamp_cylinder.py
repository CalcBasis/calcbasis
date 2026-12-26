"""mechanical/Y-4210 — sizing of a clamping cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CLAMP_LEVER, scope_error

CALC_ID = "mechanical/Y-4210"


def _formula(v, ctx):
    ratio = v["cylinder_arm"] / v["clamp_arm"]
    share = v["efficiency"] / 100.0
    force = 1000.0 * v["clamping_force"] / (ratio * share)
    lost = v["rod_diameter"] if v["side"] == "pull" else 0.0
    needed = math.sqrt(4.0 * force / (math.pi * v["pressure"]) + lost**2)
    out = {"cylinder_force": force / 1000.0, "needed_bore": needed}
    bore = v["bore"]
    if bore is not None:
        if bore <= v["rod_diameter"]:
            raise scope_error(CALC_ID, "the rod is as thick as the bore.", "Check both diameters.")
        got = v["pressure"] * math.pi / 4.0 * (bore**2 - lost**2) * ratio * share
        out["force_at_bore"] = got / 1000.0
        out["reserve"] = got / (1000.0 * v["clamping_force"])
        if out["reserve"] < 1.0:
            ctx.warn("bore_too_small", "The bore at hand does not give the clamping force needed.")
    if v["clamp_travel"] is not None:
        out["stroke"] = v["clamp_travel"] * ratio
        size = needed if bore is None else bore
        area = math.pi / 4.0 * (2.0 * size**2 - v["rod_diameter"] ** 2)
        out["fluid_per_cycle"] = v["clamps"] * out["stroke"] * area / 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sizing of a clamping cylinder",
        version="1.0.0",
        summary="Bore, stroke and fluid per cycle of an air or oil cylinder that clamps through a lever, from the clamping force, the lever arms, the pressure and the efficiency, or the force of a given bore.",
        keywords=(
            "clamping cylinder",
            "pneumatic clamp",
            "hydraulic clamp",
            "lever ratio",
            "bore",
            "夹紧气缸",
            "夹紧油缸",
            "杠杆夹紧",
            "缸径",
        ),
        inputs=(
            Param(
                "clamping_force",
                "Clamping force needed at one clamp, with its safety.",
                unit="kN",
                symbol="F_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Gauge pressure of the fluid.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cylinder_arm",
                "Distance from the pivot to the cylinder.",
                unit="mm",
                symbol="l_1",
                required=False,
                default=1.0,
                default_reason="no lever",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clamp_arm",
                "Distance from the pivot to the clamping point.",
                unit="mm",
                symbol="l_2",
                required=False,
                default=1.0,
                default_reason="no lever",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of cylinder and lever together.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "side",
                "The rod pushes or pulls to clamp.",
                kind="choice",
                choices=("push", "pull"),
                required=False,
                default="push",
                default_reason="the full piston works",
            ),
            Param(
                "rod_diameter",
                "Diameter of the rod, for pulling and for the way back.",
                unit="mm",
                symbol="d_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "bore", "Bore at hand.", unit="mm", symbol="D", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "clamp_travel",
                "Travel of the clamping point.",
                unit="mm",
                symbol="s_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clamps",
                "Clamps that work together.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one clamp",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("cylinder_force", "Force the cylinder must give.", "kN", "F_c"),
            Output("needed_bore", "Smallest bore.", "mm", "D_n"),
            Output("force_at_bore", "Clamping force with the bore at hand.", "kN", "F_b"),
            Output("reserve", "Clamping force at hand over the force needed.", "1", "q"),
            Output("stroke", "Stroke of the cylinder.", "mm", "s_1"),
            Output("fluid_per_cycle", "Volume swept by all clamps, out and back.", "L", "V"),
        ),
        formulas=(
            "F_c = F_s·l_2/(l_1·η)",
            "push: D_n = √(4·F_c/(π·p)); pull: D_n = √(4·F_c/(π·p) + d_r²)",
            "s_1 = s_2·l_1/l_2",
            "V = N·s_1·π·(2·D² − d_r²)/4",
        ),
        assumptions=(
            "Lever arms are measured square to the forces.",
            "The volume is that at working pressure, without hoses.",
        ),
        limitations=(
            "For air multiply the volume by the absolute pressure over that of the atmosphere to get free air; see the fluid power calculations.",
            "If the pressure fails the part comes loose: use a check valve, a spring or a self-locking clamp.",
        ),
        sources=(CLAMP_LEVER,),
        related=(
            "mechanical/Y-4203",
            "mechanical/Y-4204",
            "mechanical/Y-4201",
        ),
        formula=_formula,
    )
)
