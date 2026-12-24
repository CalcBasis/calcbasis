"""mechanical/Q-2302 — total head of a pump from gauge readings."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G, circle, scope_error

CALC_ID = "mechanical/Q-2302"


def _formula(v, ctx):
    q = v["flow"] / 3600.0
    u2, u1 = q / circle(v["discharge_diameter"]), q / circle(v["suction_diameter"])
    pressure = 1000.0 * (v["discharge_pressure"] - v["suction_pressure"]) / (v["density"] * G)
    height = v["discharge_gauge_height"] - v["suction_gauge_height"]
    velocity = (u2 * u2 - u1 * u1) / (2.0 * G)
    head = pressure + height + velocity + v["pipe_loss"]
    if head <= 0.0:
        raise scope_error(
            CALC_ID, "the readings give no positive head.", "Check that the two gauges are not exchanged."
        )
    return {
        "head": head,
        "pressure_head": pressure,
        "height_part": height,
        "velocity_part": velocity,
        "discharge_velocity": u2,
        "suction_velocity": u1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Total head of a pump from gauge readings",
        version="1.0.0",
        summary="Total head of a pump from the pressure gauges at suction and discharge, corrected for the height of the gauges, the velocity in the two pipes and the loss between the gauges and the pump.",
        keywords=(
            "pump test head",
            "total dynamic head from gauges",
            "gauge elevation correction",
            "velocity head correction",
            "TDH measurement",
            "实测扬程",
            "压力表换算扬程",
            "真空表",
            "速度头",
            "扬程测定",
        ),
        inputs=(
            Param("discharge_pressure", "Reading of the discharge gauge.", unit="kPa", symbol="p_2"),
            Param(
                "suction_pressure",
                "Reading of the suction gauge, negative for a vacuum.",
                unit="kPa",
                symbol="p_1",
                hard_min=-101.325,
            ),
            Param(
                "discharge_gauge_height",
                "Height of the discharge gauge above any level.",
                unit="m",
                symbol="z_2",
                required=False,
                default=0.0,
                default_reason="both gauges at the same height",
            ),
            Param(
                "suction_gauge_height",
                "Height of the suction gauge above the same level.",
                unit="m",
                symbol="z_1",
                required=False,
                default=0.0,
                default_reason="both gauges at the same height",
            ),
            Param("flow", "Flow during the reading.", unit="m**3/h", symbol="Q", hard_min=0.0),
            Param(
                "discharge_diameter",
                "Inside diameter of the pipe at the discharge gauge.",
                unit="mm",
                symbol="d_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_diameter",
                "Inside diameter of the pipe at the suction gauge.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pipe_loss",
                "Friction loss between the gauges and the flanges of the pump.",
                unit="m",
                symbol="h_l",
                required=False,
                default=0.0,
                default_reason="gauges next to the pump",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("head", "Total head.", "m", "H"),
            Output("pressure_head", "Part from the readings.", "m", "H_p"),
            Output("height_part", "Part from the height of the gauges.", "m", "H_z"),
            Output("velocity_part", "Part from the velocities.", "m", "H_u"),
            Output("discharge_velocity", "Velocity at the discharge gauge.", "m/s", "u_2"),
            Output("suction_velocity", "Velocity at the suction gauge.", "m/s", "u_1"),
        ),
        formulas=(
            "H_p = (p_2 − p_1)/(ρ·g)",
            "H_z = z_2 − z_1",
            "u_i = 4·Q/(π·d_i²), H_u = (u_2² − u_1²)/(2·g)",
            "H = H_p + H_z + H_u + h_l",
        ),
        assumptions=(
            "The gauge lines are full of the pumped liquid up to the gauge, so the height of the gauge itself counts.",
            "The flow is even over the pipe at the taps.",
        ),
        limitations=(
            "When the suction line of a vacuum gauge is full of air, use the height of the tap and not that of the gauge.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/P-338",
            "mechanical/Q-1102",
            "mechanical/P-337",
        ),
        formula=_formula,
    )
)
