"""mechanical/Q-4007 — lift and gap velocity of the valves of a plunger pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CONTINUITY, KINEMATICS, bisect, circle, scope_error

CALC_ID = "mechanical/Q-4007"


def _formula(v, ctx):
    if v["web_share"] >= 0.9:
        raise scope_error(
            CALC_ID, "the webs would close the seat.", "Give the covered share of the seat, usually below 0.4."
        )
    ratio = v["rod_ratio"]

    def velocity(angle):
        s, c = math.sin(angle), math.cos(angle)
        return s * (1.0 + ratio * c / math.sqrt(1.0 - (ratio * s) ** 2))

    def fall(angle, step=1e-6):
        return velocity(angle - step) - velocity(angle + step)

    peak = velocity(bisect(fall, 0.2, 0.5 * math.pi + 1e-6)) if ratio > 0.0 else 1.0
    omega = v["speed"] * math.pi / 30.0
    flow = circle(v["plunger_diameter"]) * v["stroke"] / 2000.0 * omega * peak / v["valves"]  # m³/s
    seat = v["seat_diameter"] / 1000.0
    around = math.pi * seat * math.cos(math.radians(v["seat_angle"]))
    free = circle(v["seat_diameter"]) * (1.0 - v["web_share"])
    out = {
        "peak_flow": 60000.0 * flow,
        "seat_velocity": flow / free,
        "full_opening_lift": 1000.0 * free / around,
        "stroke_time": 30000.0 / v["speed"],
    }
    if v["lift"] is not None:
        out["gap_velocity"] = flow / (around * v["lift"] / 1000.0)
        if v["lift"] > out["full_opening_lift"]:
            ctx.warn("useless_lift", "Beyond the full opening more lift only makes the valve close later and harder.")
    if v["allowed_gap_velocity"] is not None:
        out["needed_lift"] = 1000.0 * flow / (around * v["allowed_gap_velocity"])
        if v["lift"] is not None and v["lift"] < out["needed_lift"] * (1.0 - 1e-12):
            ctx.warn("gap_too_fast", "At this lift the velocity in the gap exceeds the allowed one.")
        if out["needed_lift"] > out["full_opening_lift"]:
            ctx.warn("seat_too_small", "Even fully open the gap is too fast: use a larger seat or more valves.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lift and gap velocity of the valves of a plunger pump",
        version="1.0.0",
        summary="Velocity through the seat and through the gap of the suction or discharge valve of a plunger or piston pump at its largest flow, the lift that keeps the gap velocity within a limit, and the time that the valve has to close.",
        keywords=(
            "pump valve lift",
            "valve gap velocity",
            "seat velocity plunger pump",
            "reciprocating pump valve",
            "泵阀升程",
            "阀隙流速",
            "阀座流速",
            "往复泵阀",
        ),
        inputs=(
            Param(
                "plunger_diameter",
                "Diameter of the plunger.",
                unit="mm",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s_h", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crank.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_ratio",
                "Crank radius over the length of the connecting rod.",
                symbol="λ",
                required=False,
                default=0.0,
                default_reason="long rod, sine motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "valves",
                "Equal valves side by side for one plunger and one direction.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one valve",
                hard_min=1.0,
                whole=True,
            ),
            Param("seat_diameter", "Bore of the seat.", unit="mm", symbol="d_s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "web_share",
                "Share of the seat area that webs cover.",
                symbol="s_w",
                required=False,
                default=0.0,
                default_reason="open seat",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "seat_angle",
                "Angle of the cone of the seat to the plane of the seat: 0 for a flat valve.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="flat seat",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "lift",
                "Lift of the valve, when it is given.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_gap_velocity",
                "Velocity allowed in the gap.",
                unit="m/s",
                symbol="c_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("peak_flow", "Largest flow through one valve.", "L/min", "q_p"),
            Output("seat_velocity", "Velocity in the seat at this flow.", "m/s", "c_s"),
            Output("gap_velocity", "Velocity in the gap at the given lift.", "m/s", "c_g"),
            Output("needed_lift", "Lift that keeps the allowed velocity.", "mm", "h_n"),
            Output("full_opening_lift", "Lift at which the gap is as large as the free seat.", "mm", "h_f"),
            Output("stroke_time", "Time of one stroke, half a turn.", "ms", "t_h"),
        ),
        formulas=(
            "q_p = π/4·d_p²·(s_h/2)·ω·max x'/z, x' = sin φ + λ·sin φ·cos φ/√(1 − λ²·sin² φ)",
            "c_s = q_p/[π/4·d_s²·(1 − s_w)]",
            "c_g = q_p/(π·d_s·h·cos α), h_n = q_p/(π·d_s·c_z·cos α)",
        ),
        assumptions=(
            "The valve follows the plunger, so the largest flow passes at its largest velocity.",
            "The gap of a cone is measured at right angles to its face at the bore of the seat.",
        ),
        limitations=(
            "Spring, mass and delay of the valve are not modelled.",
            "Allowed velocities depend on liquid, solids and material: take them from the maker or the standard in use.",
        ),
        sources=(
            KINEMATICS,
            CONTINUITY,
        ),
        related=(
            "mechanical/Q-4001",
            "mechanical/Q-4003",
            "mechanical/Q-4005",
        ),
        formula=_formula,
    )
)
