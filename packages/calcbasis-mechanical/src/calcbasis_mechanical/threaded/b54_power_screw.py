"""mechanical/B-54 — power screw: torque to raise and lower a load, efficiency, self-locking."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS


def _formula(v, ctx):
    force, dm, lead = v["load"], v["mean_diameter"], v["lead"]
    mu = v["thread_friction"] / math.cos(math.radians(v["flank_angle"]))  # effective friction on an inclined flank
    circumference = math.pi * dm
    if circumference - mu * lead <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-54 does not apply to these inputs: with this lead and friction the screw jams, so no "
            "torque can raise the load. No result is returned.",
            hint="Check the lead (pitch times the number of starts) against the mean diameter, and the friction.",
        )
    if v["collar_friction"] > 0.0 and v["collar_diameter"] <= 0.0:
        raise CalcError(
            "missing_input",
            "mechanical/B-54 needs collar_diameter when collar_friction is given.",
            hint="Give the mean diameter of the thrust collar, or leave collar_friction out for a rolling bearing.",
            details={"missing": ["collar_diameter"]},
        )
    arm = force * dm / 2.0  # N·mm
    thread_raise = arm * (lead + mu * circumference) / (circumference - mu * lead)
    thread_lower = arm * (mu * circumference - lead) / (circumference + mu * lead)
    collar = force * v["collar_friction"] * v["collar_diameter"] / 2.0
    torque_raise = thread_raise + collar
    out = {
        "torque_raise": torque_raise / 1000.0,
        "torque_lower": (thread_lower + collar) / 1000.0,
        "efficiency": force * lead / (2.0 * math.pi * torque_raise),
        "lead_angle": math.degrees(math.atan(lead / circumference)),
        "self_locking_ratio": mu * circumference / lead,
        "thread_torque_raise": thread_raise / 1000.0,
        "collar_torque": collar / 1000.0,
    }
    if thread_lower + collar <= 0.0:
        ctx.warn(
            "not_self_locking",
            "The load lowers itself: the screw overhauls and needs a brake or a holding torque.",
        )
    elif thread_lower <= 0.0:
        ctx.warn(
            "thread_not_self_locking",
            "The thread alone would overhaul; only the collar friction holds the load. Vibration or a "
            "lubricated collar can release it.",
        )
    return out


register(
    Calculation(
        id="mechanical/B-54",
        name="Power screw: torque, efficiency and self-locking",
        version="1.1.0",
        summary=(
            "Torque to raise and to lower a load with a power screw (lead screw, screw jack, clamp spindle) with "
            "square, Acme or trapezoidal thread, including collar friction, and the efficiency. Tells whether "
            "the screw is self-locking, that is whether the load stays up without a brake. Uses the "
            "inclined-plane model of the thread at its mean diameter."
        ),
        keywords=(
            "power screw",
            "lead screw",
            "screw jack",
            "Acme thread",
            "trapezoidal thread",
            "square thread",
            "self-locking",
            "overhauling",
            "screw efficiency",
            "传动螺纹",
            "梯形螺纹",
            "丝杠",
            "自锁",
        ),  # fmt: skip
        inputs=(
            Param("load", "Axial load on the screw.", unit="N", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mean_diameter",
                "Mean (pitch) diameter of the thread: major diameter minus half the pitch for square, Acme and "
                "trapezoidal threads.",
                unit="mm",
                symbol="d_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lead",
                "Axial advance per turn: the pitch times the number of thread starts.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flank_angle",
                "Half of the thread angle, measured in the axial plane: 0° for a square thread, 14.5° for Acme, "
                "15° for ISO trapezoidal. No default.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "thread_friction",
                "Friction coefficient between screw and nut. No default: it depends on materials and lubrication "
                "(about 0.08 to 0.20 for lubricated steel on bronze or steel).",
                unit="1",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=0.5,
                range_reason="Sliding friction of lubricated or dry metal pairs.",
            ),
            Param(
                "collar_friction",
                "Friction coefficient at the thrust collar.",
                unit="1",
                symbol="μ_c",
                default=0.0,
                default_reason="Rolling thrust bearing, whose friction is negligible.",
                hard_min=0.0,
            ),
            Param(
                "collar_diameter",
                "Mean diameter of the thrust collar.",
                unit="mm",
                symbol="d_c",
                default=0.0,
                default_reason="No collar friction.",
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("torque_raise", "Torque to move the load against the force.", "N*m", "T_R"),
            Output(
                "torque_lower", "Torque to move the load with the force; negative if it lowers itself.", "N*m", "T_L"
            ),
            Output("efficiency", "Work on the load over work put in, when raising.", "1", "e"),
            Output(
                "self_locking_ratio",
                "μ · π · d_m / (l · cos α): above 1 the thread holds the load without collar friction.",
                "1",
            ),
            Output("lead_angle", "Lead angle at the mean diameter.", "deg", "λ", intermediate=True),
            Output("thread_torque_raise", "Thread part of the raising torque.", "N*m", intermediate=True),
            Output("collar_torque", "Collar friction torque.", "N*m", "T_c", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "T_R = (F · d_m / 2) · (l + π · μ · d_m · sec α) / (π · d_m − μ · l · sec α) + T_c",
            "T_L = (F · d_m / 2) · (π · μ · d_m · sec α − l) / (π · d_m + μ · l · sec α) + T_c",
            "T_c = F · μ_c · d_c / 2",
            "e = F · l / (2π · T_R)",
            "self-locking: π · μ · d_m · sec α > l",
        ),
        assumptions=(
            "The thread is an inclined plane wrapped around the mean diameter; the load is spread evenly "
            "over the engaged threads.",
            "The lead angle is small, so the flank angle in the axial plane is used for the normal force.",
            "Static or slow motion: one friction coefficient for raising and lowering.",
        ),
        limitations=(
            "Stresses in the screw and nut threads, buckling of the screw and wear (bearing pressure) are not checked.",
            "Not for ball screws, whose friction is rolling.",
            "For fastener threads tightened to a preload use mechanical/B-02-long.",
        ),
        sources=(MACHINE_DESIGN_TEXTS,),
        related=("mechanical/B-02-long", "mechanical/B-51", "mechanical/B-07"),
        formula=_formula,
    )
)
