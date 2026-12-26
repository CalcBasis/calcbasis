"""mechanical/Y-6010 — crank press check: force over the stroke and energy."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CRANK_PRESS, need, scope_error

CALC_ID = "mechanical/Y-6010"


WHEEL = ("flywheel_inertia", "flywheel_speed")


def _formula(v, ctx):
    crank, rod = v["stroke"] / 2.0, v["rod_length"]
    if rod <= crank:
        raise scope_error(CALC_ID, "the rod is not longer than the crank.", "Check stroke and rod_length.")
    if max(v["rated_distance"], v["working_height"]) > v["stroke"]:
        raise scope_error(CALC_ID, "a height lies above the top of the stroke.", "Keep heights within the stroke.")

    def angle_at(height):
        """Crank angle before the bottom, from the triangle of crank, rod and slide."""
        far = crank + rod - height
        value = (far**2 + crank**2 - rod**2) / (2.0 * far * crank)
        return math.acos(max(-1.0, min(1.0, value)))

    def arm(angle):
        """Torque per force: speed of the slide per angular speed of the crank."""
        side = crank * math.sin(angle)
        return side * (1.0 + crank * math.cos(angle) / math.sqrt(rod**2 - side**2))

    torque = v["rated_force"] * arm(angle_at(v["rated_distance"]))
    work_angle = angle_at(v["working_height"])

    def allowed(angle):
        lever = arm(angle)
        return v["rated_force"] if lever * v["rated_force"] <= torque else torque / lever

    limit = min(allowed(work_angle), v["rated_force"])
    out = {
        "allowed_force": limit,
        "force_use": 100.0 * v["needed_force"] / limit,
        "rated_torque": torque / 1000.0,
        "crank_angle": math.degrees(work_angle),
        "midstroke_force": allowed(angle_at(crank)),
    }
    if v["needed_force"] > limit * (1.0 + 1e-9):
        ctx.warn(
            "overload", "The press may not give this force at this height: take a larger press or start the work lower."
        )
    if any(v[k] is not None for k in WHEEL):
        need(CALC_ID, v, WHEEL, "the energy of the flywheel")
        omega = v["flywheel_speed"] * math.pi / 30.0
        drop = v["slowdown"] / 100.0
        energy = v["flywheel_inertia"] * omega**2 / 2.0 * drop * (2.0 - drop) / 1000.0
        out |= {"energy": energy, "energy_use": 100.0 * v["needed_work"] / energy}
        if v["needed_work"] > energy * (1.0 + 1e-9):
            ctx.warn(
                "too_little_energy", "The flywheel slows down more than allowed: take fewer strokes or a larger press."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crank press check: force over the stroke and energy",
        version="1.0.0",
        summary="Force that a crank press may give at a height above the bottom of the stroke, from its rated force and rated distance, and the share of the flywheel energy that the work takes.",
        keywords=(
            "crank press",
            "rated tonnage",
            "rated distance",
            "torque limit",
            "flywheel energy",
            "曲柄压力机",
            "公称压力行程",
            "许用负荷曲线",
            "飞轮能量",
            "吨位校核",
        ),
        inputs=(
            Param(
                "rated_force",
                "Rated force of the press.",
                unit="kN",
                symbol="F_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_distance",
                "Distance above the bottom at which the rated force is allowed.",
                unit="mm",
                symbol="s_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke of the slide.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_length",
                "Length of the connecting rod.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "working_height",
                "Height above the bottom at which the work starts.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "needed_force",
                "Largest force needed at or below that height.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "needed_work",
                "Work needed in one stroke.",
                unit="kJ",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="not checked",
                hard_min=0.0,
            ),
            Param(
                "flywheel_inertia",
                "Moment of inertia of the flywheel.",
                unit="kg*m**2",
                symbol="J",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flywheel_speed",
                "Speed of the flywheel.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slowdown",
                "Drop of the flywheel speed allowed in one stroke.",
                unit="percent",
                symbol="d",
                required=False,
                default=10.0,
                default_reason="a common limit for steady running",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("allowed_force", "Force allowed at the working height.", "kN", "F_a"),
            Output("force_use", "Force needed over force allowed.", "percent", "u_F"),
            Output("rated_torque", "Torque on the crank that goes with the rating.", "kN*m", "M_n"),
            Output("crank_angle", "Crank angle before the bottom at the working height.", "deg", "φ"),
            Output("midstroke_force", "Force allowed half way up.", "kN", "F_h"),
            Output("energy", "Work that the flywheel gives within the slowdown.", "kJ", "W_a"),
            Output("energy_use", "Work needed over work available.", "percent", "u_W"),
        ),
        formulas=(
            "s = r·(1 − cos φ) + l − √(l² − r²·sin² φ), r = H/2",
            "a(φ) = r·sin φ·(1 + r·cos φ/√(l² − r²·sin² φ))",
            "M_n = F_n·a(φ_n), F_a = min(F_n, M_n/a(φ))",
            "W_a = J·ω²·(1 − (1 − d)²)/2",
        ),
        assumptions=(
            "The torque of clutch and gears is the limit above the rated distance, the frame below it.",
            "Friction in the joints is left out.",
        ),
        limitations=(
            "Presses with a link drive or an eccentric gear have other curves; use the curve in the manual when there is one.",
            "The motor must bring the flywheel back to speed before the next stroke.",
        ),
        sources=(CRANK_PRESS,),
        related=(
            "mechanical/Y-5210",
            "mechanical/Y-5006",
            "mechanical/M-8104",
        ),
        formula=_formula,
    )
)
