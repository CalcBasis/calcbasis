"""mechanical/Y-1005 — cut checked against the torque, power and speed of a spindle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, SPINDLE, scope_error, spindle_speed

CALC_ID = "mechanical/Y-1005"


def _formula(v, ctx):
    n = spindle_speed(v["cutting_speed"], v["diameter"])
    if n > v["highest_speed"] * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID,
            f"the cut needs {n:.4g} rpm, more than the spindle can turn.",
            "Lower the cutting speed or take a larger diameter.",
        )
    base = 30000.0 * v["efficiency"] * v["rated_power"] / (math.pi * v["rated_torque"])
    available = v["rated_torque"] * min(1.0, base / n)
    torque = v["cutting_force"] * v["diameter"] / 2000.0
    if torque > available:
        ctx.warn(
            "spindle_overloaded",
            "The cut needs more torque than the spindle has at this speed: reduce depth, width or feed"
            + (", or take a smaller diameter." if n <= base else " or the cutting speed."),
        )
    return {
        "spindle_speed": n,
        "base_speed": base,
        "torque": torque,
        "power": v["cutting_force"] * v["cutting_speed"] / 60000.0,
        "available_torque": available,
        "utilization": torque / available,
        "largest_force": 2000.0 * available / v["diameter"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cut checked against the torque, power and speed of a spindle",
        version="1.0.0",
        summary="Torque and power that a cutting force needs at a spindle, compared with a drive of constant torque below its base speed and constant power above, and the largest cutting force that the machine can hold.",
        keywords=(
            "spindle torque",
            "spindle power",
            "base speed",
            "machine tool capacity",
            "constant power range",
            "主轴扭矩",
            "主轴功率",
            "基速",
            "机床能力校核",
        ),
        inputs=(
            Param(
                "cutting_force",
                "Tangential cutting force, summed over all teeth in the cut.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
            ),
            Param(
                "diameter",
                "Diameter at which the force acts.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rated_power",
                "Power of the spindle motor.",
                unit="kW",
                symbol="P_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_torque",
                "Largest torque at the spindle at low speed.",
                unit="N*m",
                symbol="M_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_speed",
                "Highest spindle speed.",
                unit="rpm",
                symbol="n_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to spindle.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("spindle_speed", "Spindle speed for the cutting speed.", "rpm", "n"),
            Output("base_speed", "Speed from which the power is constant.", "rpm", "n_b"),
            Output("torque", "Torque of the cut.", "N*m", "M_c"),
            Output("power", "Power of the cut.", "kW", "P_c"),
            Output("available_torque", "Torque that the spindle has at this speed.", "N*m", "M_a"),
            Output(
                "utilization",
                "Torque of the cut over the torque available; the same ratio holds for the power.",
                "1",
                "u",
            ),
            Output("largest_force", "Cutting force that uses the spindle fully.", "N", "F_max"),
        ),
        formulas=(
            "n = 1000·v_c/(π·D)",
            "n_b = 30000·η·P_r/(π·M_r)",
            "M_c = F_c·D/2000, P_c = F_c·v_c/60000",
            "M_a = M_r·min(1; n_b/n)",
            "u = M_c/M_a, F_max = 2000·M_a/D",
        ),
        assumptions=(
            "The torque is constant up to the base speed and the power is constant from there to the highest speed.",
            "The losses take the same share at every speed.",
        ),
        limitations=(
            "Many spindles lose power near their highest speed, and allow more for a short time; use the diagram of the maker then.",
            "Bearings and tool holder may limit the force before the drive does.",
        ),
        sources=(
            SPINDLE,
            POWER,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-1205",
            "mechanical/Y-2001",
            "mechanical/Y-2103",
        ),
        formula=_formula,
    )
)
