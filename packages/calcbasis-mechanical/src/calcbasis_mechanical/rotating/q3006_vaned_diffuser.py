"""mechanical/Q-3006 — vaned diffuser of a pump: throat and channel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIFFUSER_CHANNEL, VANED_DIFFUSER, G, scope_error

CALC_ID = "mechanical/Q-3006"


def _formula(v, ctx):
    flow = v["flow"] / 3600.0
    d2, b2, d3, b3 = (v[k] / 1000.0 for k in ("impeller_diameter", "impeller_width", "vane_diameter", "vane_width"))
    if d3 < d2:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the vanes begin inside the impeller.", hint="Check vane_diameter."
        )
    swirl = v["swirl_velocity"]
    radial = flow / (math.pi * d2 * b2)
    leaving = math.hypot(swirl, radial)
    at_vanes = swirl * d2 / d3
    inward = flow / (math.pi * d3 * b3)
    throat = v["throat_velocity_ratio"] * leaving
    area = flow / throat
    width = area / (v["vanes"] * b3)
    if v["vanes"] * width >= math.pi * d3:
        raise scope_error(
            CALC_ID, "the throats do not fit on the circumference.", "Raise vane_width or the throat velocity."
        )
    slack = math.sqrt(area / (math.pi * v["vanes"])) * (math.sqrt(v["area_ratio"]) - 1.0)
    end = throat / v["area_ratio"]
    out = {
        "leaving_velocity": leaving,
        "leaving_angle": math.degrees(math.atan2(radial, swirl)),
        "vane_angle": math.degrees(math.atan2(inward, at_vanes)),
        "vane_velocity": math.hypot(at_vanes, inward),
        "throat_velocity": throat,
        "throat_area": 1e6 * area,
        "throat_width": 1000.0 * width,
        "needed_length": 1000.0 * slack / math.tan(math.radians(v["cone_angle"]) / 2.0),
        "exit_velocity": end,
        "ideal_head": (leaving**2 - end**2) / (2.0 * G),
        "ideal_recovery": 1.0 - (end / leaving) ** 2,
    }
    angle = v["cone_angle"]
    if v["channel_length"] is not None:
        angle = math.degrees(2.0 * math.atan(1000.0 * slack / v["channel_length"]))
        out["present_cone_angle"] = angle
    if angle > 10.0 * (1.0 + 1e-9) and v["area_ratio"] > 1.0:
        ctx.warn("wide_cone", "The cone angle is above the usual 7° to 10°: the flow may separate from the vanes.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vaned diffuser of a pump: throat and channel",
        version="1.0.0",
        summary="Flow angle at the vanes of a pump diffuser, throat area and throat width of each channel, length of the channel for a chosen cone angle or the cone angle of a given length, and the head that the diffuser can recover.",
        keywords=(
            "vaned diffuser",
            "diffuser throat",
            "cone angle",
            "guide vanes",
            "multistage pump",
            "pressure recovery",
            "导叶",
            "扩压器",
            "喉部面积",
            "扩散角",
            "多级泵",
            "压力恢复",
        ),
        inputs=(
            Param(
                "flow", "Flow through the diffuser.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "impeller_diameter",
                "Outlet diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_width",
                "Outlet width of the impeller.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "swirl_velocity",
                "Tangential velocity of the liquid behind the impeller.",
                unit="m/s",
                symbol="c_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vane_diameter",
                "Diameter at the leading edges of the vanes.",
                unit="mm",
                symbol="D_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vane_width",
                "Width of the diffuser channels.",
                unit="mm",
                symbol="b_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("vanes", "Number of vanes.", symbol="Z", hard_min=3.0, hard_max=40.0, whole=True),
            Param(
                "throat_velocity_ratio",
                "Velocity in the throat over the velocity that leaves the impeller. The source gives it as a chart over the flow angle.",
                symbol="k_t",
                hard_min=0.2,
                hard_max=1.2,
            ),
            Param(
                "area_ratio",
                "Area at the end of a channel over its throat area.",
                symbol="A_r",
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "cone_angle",
                "Full angle of the cone with the same areas and length.",
                unit="deg",
                symbol="θ",
                required=False,
                default=8.0,
                default_reason="value used in the source",
                hard_min=2.0,
                hard_max=30.0,
            ),
            Param(
                "channel_length",
                "Length of the channel that is present, from the throat to the end.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("leaving_velocity", "Velocity behind the impeller.", "m/s", "c_2"),
            Output("leaving_angle", "Flow angle there, from the tangential direction.", "deg", "α_2"),
            Output("vane_angle", "Flow angle at the vanes, which is the vane angle for the least loss.", "deg", "α_3"),
            Output("vane_velocity", "Velocity at the leading edges.", "m/s", "c_3"),
            Output("throat_velocity", "Velocity in the throats.", "m/s", "c_t"),
            Output("throat_area", "Area of all throats together.", "mm**2", "A_t"),
            Output("throat_width", "Width of one throat.", "mm", "a_t"),
            Output("needed_length", "Length of a channel for the cone angle.", "mm", "L_o"),
            Output("present_cone_angle", "Cone angle of the channel that is present.", "deg", "θ_o"),
            Output("exit_velocity", "Velocity at the end of the channels.", "m/s", "c_4"),
            Output("ideal_head", "Head that the diffuser would recover without loss.", "m", "H_r"),
            Output("ideal_recovery", "The same over the velocity head behind the impeller.", "1", "c_p"),
        ),
        formulas=(
            "c_2 = √(c_u² + c_m²), c_m = Q/(π·D_2·b_2), tan α_2 = c_m/c_u",
            "tan α_3 = Q/(π·b_3·c_u·D_2)",
            "c_t = k_t·c_2, A_t = Q/c_t, a_t = A_t/(Z·b_3)",
            "L_o = √(A_t/(π·Z))·(√A_r − 1)/tan(θ/2)",
            "c_4 = c_t/A_r, H_r = (c_2² − c_4²)/(2·g), c_p = 1 − c_4²/c_2²",
        ),
        assumptions=(
            "Between impeller and vanes the swirl keeps its moment and there is no friction.",
            "All channels carry the same flow.",
            "The velocity is even over throat and channel end.",
        ),
        limitations=(
            "The throat velocity ratio decides the match with the impeller and must come from the chart of the source or from tests.",
            "Real recovery is lower than the ideal one.",
            "Pressure pulses from the gap to the impeller and from the pairing of blade and vane numbers are not checked.",
        ),
        sources=(
            VANED_DIFFUSER,
            DIFFUSER_CHANNEL,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-3005",
            "mechanical/Q-7303",
        ),
        formula=_formula,
    )
)
