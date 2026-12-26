"""mechanical/Y-4205 — clamping force of a machine vise."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-4205"


def _formula(v, ctx):
    load = math.hypot(v["force_along"], v["force_up"])
    if load <= 0.0:
        raise scope_error(CALC_ID, "there is no force to hold.", "Give the cutting force.")
    needed = v["wanted_safety"] * load / (2.0 * v["friction"])
    out = {"needed_force": needed / 1000.0, "load": load}
    screw = None
    if v["screw_pitch"] is not None and v["screw_efficiency"] is not None:
        screw = 2000.0 * math.pi * v["screw_efficiency"] / 100.0 / v["screw_pitch"]  # N per N·m
        out["needed_torque"] = needed / screw
    force = None if v["clamping_force"] is None else 1000.0 * v["clamping_force"]
    if v["handle_torque"] is not None:
        reject_unused(CALC_ID, v, ("clamping_force",), "the torque on the handle is given")
        need(CALC_ID, v, ("screw_pitch", "screw_efficiency"), "with the torque on the handle")
        force = screw * v["handle_torque"]
    if force is not None:
        out["force"] = force / 1000.0
        out["safety"] = 2.0 * v["friction"] * force / load
        if out["safety"] < v["wanted_safety"]:
            ctx.warn("may_slip", "The safety against slip is below the value wanted.")
    if v["contact_area"] is not None:
        out["jaw_pressure"] = (needed if force is None else force) / (100.0 * v["contact_area"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clamping force of a machine vise",
        version="1.0.0",
        summary="Clamping force that a vise needs so that the part does not slip under the cutting forces, the force from the torque on the handle, the safety, and the pressure on the jaws.",
        keywords=(
            "machine vise",
            "vice clamping force",
            "friction",
            "handle torque",
            "slip",
            "平口钳",
            "虎钳",
            "夹紧力",
            "防滑",
            "手柄扭矩",
        ),
        inputs=(
            Param("force_along", "Cutting force along the jaws.", unit="N", symbol="F_x", hard_min=0.0),
            Param(
                "force_up",
                "Cutting force that lifts the part out.",
                unit="N",
                symbol="F_z",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Friction coefficient at the jaws.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param("wanted_safety", "Safety against slip wanted.", symbol="S_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "clamping_force",
                "Clamping force at hand.",
                unit="kN",
                symbol="F_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "handle_torque",
                "Torque on the handle, to get the force.",
                unit="N*m",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_pitch",
                "Pitch of the screw, with the torque.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_efficiency",
                "Efficiency of screw and thrust bearing, with the torque.",
                unit="percent",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "contact_area",
                "Area of the part on one jaw.",
                unit="cm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("needed_force", "Clamping force needed.", "kN", "F_n"),
            Output("load", "Resulting force that must be held.", "N", "F_r"),
            Output("force", "Clamping force at hand.", "kN", "F_h"),
            Output("safety", "Safety against slip.", "1", "S"),
            Output("needed_torque", "Torque on the handle for the force needed.", "N*m", "M_n"),
            Output(
                "jaw_pressure", "Pressure on the part at the force at hand, or else at the force needed.", "MPa", "p_j"
            ),
        ),
        formulas=(
            "F_r = √(F_x² + F_z²)",
            "F_n = S_w·F_r/(2·μ)",
            "F_h = 2·π·η·M/p",
            "S = 2·μ·F_h/F_r",
        ),
        assumptions=(
            "Both jaws hold by friction with the same coefficient.",
            "Forces across the jaws are taken by the fixed jaw.",
        ),
        limitations=(
            "Tipping of a part that stands high above the jaws is not covered.",
            "Power vises with a booster do not follow the torque formula: use the force from their maker.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/Y-4203",
            "mechanical/Y-4204",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)
