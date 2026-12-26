"""mechanical/N-4204 — force to open a door against air pressure."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, scope_error

CALC_ID = "mechanical/N-4204"


def _formula(v, ctx):
    wide, arm = v["door_width"], v["door_width"] - v["knob_distance"]
    if arm <= 0.0:
        raise scope_error(CALC_ID, "the knob lies outside the door.", "Check the distance from the edge.")
    closer, allowed = v["closer_force"], v["allowed_force"]
    if closer >= allowed:
        raise scope_error(CALC_ID, "the closer alone needs more than the allowed force.", "Take a weaker closer.")
    lever = wide * wide * v["door_height"] / (2.0 * arm)  # force per pressure, m²
    out = {"largest_pressure": (allowed - closer) / lever}
    if v["pressure"] is not None:
        out["pressure_force"] = lever * v["pressure"]
        out["opening_force"] = closer + out["pressure_force"]
        if out["opening_force"] > allowed * (1.0 + 1e-9):
            ctx.warn("door_too_heavy", "The door needs more than the allowed force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force to open a door against air pressure (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Force at the knob that opens a door against its closer and the pressure of a smoke control system, "
            "and the largest pressure at a given force, after equation 2.8 of NBS Handbook 141."
        ),
        keywords=(
            "door opening force",
            "smoke control pressure difference",
            "door closer force",
            "pressurized stairwell door",
            "maximum allowable pressure difference",
            "开门力",
            "门把手 推力",
            "压差 开门",
            "美国方法 开门力",
            "闭门器",
        ),
        inputs=(
            Param("door_width", "Width of the door.", unit="m", symbol="W", hard_min=0.0, hard_min_exclusive=True),
            Param("door_height", "Height of the door.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "knob_distance",
                "Distance from the knob to the edge on the knob side.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                default=0.075,
                default_reason="usual position, about 3 in",
            ),
            Param(
                "closer_force",
                "Force at the knob that overcomes the closer; usually 13 to 90 N.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
            ),
            Param("pressure", "Pressure across the door.", unit="Pa", symbol="Δp", hard_min=0.0, required=False),
            Param(
                "allowed_force",
                "Largest force at the knob; look it up in the local code. The handbook uses 178 N (40 lb) and 222 N in its examples.",
                unit="N",
                symbol="F_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("opening_force", "Force that opens the door at the given pressure.", "N", "F"),
            Output("pressure_force", "Part of it that comes from the pressure.", "N", "F_p"),
            Output("largest_pressure", "Largest pressure at the allowed force.", "Pa", "Δp_m"),
        ),
        formulas=(
            "F_p = W·(W·H)·Δp/[2·(W − d)]",
            "F = F_c + F_p",
            "Δp_m = 2·(F_a − F_c)·(W − d)/[W·(W·H)]",
        ),
        assumptions=("The force acts at the knob, across the door. The hinges turn without friction.",),
        limitations=(
            "The Chinese rule with the moment of the closer is in mechanical/N-4203.",
            ("The forces of the handbook are high. Current codes and rules for access set their own, lower limits."),
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-4203",
            "mechanical/N-4209",
        ),
        formula=_formula,
    )
)
