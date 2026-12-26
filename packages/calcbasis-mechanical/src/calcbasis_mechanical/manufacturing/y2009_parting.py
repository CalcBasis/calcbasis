"""mechanical/Y-2009 — force, torque and power in parting and grooving."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, RAKE, WEAR, specific_force, spindle_speed

CALC_ID = "mechanical/Y-2009"


def _formula(v, ctx):
    exponent = v["thickness_exponent"]
    kc = specific_force(v["unit_cutting_force"], exponent, v["feed"], v["rake_angle"], v["force_factor"])
    force = kc * v["blade_width"] * v["feed"]
    power = force * v["cutting_speed"] / 60000.0
    out = {
        "cutting_force": force,
        "specific_force": kc,
        "torque": force * v["diameter"] / 2000.0,
        "power": power,
        "motor_power": power / v["efficiency"],
        "spindle_speed": spindle_speed(v["cutting_speed"], v["diameter"]),
        "removal_rate": v["blade_width"] * v["feed"] * v["cutting_speed"],
    }
    if v["power_limit"] is not None:
        out["largest_feed"] = v["feed"] * (v["power_limit"] / out["motor_power"]) ** (1.0 / (1.0 - exponent))
        if out["motor_power"] > v["power_limit"] * (1.0 + 1e-9):
            ctx.warn("too_much_power", "The cut needs more than the motor gives; lower feed, speed or blade width.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force, torque and power in parting and grooving",
        version="1.0.0",
        summary="Cutting force of a parting or grooving blade from its width and feed, torque and power at the outside, the motor power, and the highest feed and width for a power limit.",
        keywords=(
            "parting off",
            "grooving",
            "cut-off",
            "blade width",
            "切断",
            "切槽",
            "切断刀",
            "切削功率",
            "扭矩",
        ),
        inputs=(
            Param(
                "blade_width",
                "Width of the blade in the cut.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Outside diameter of the work.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Cutting speed at the outside.",
                unit="m/min",
                symbol="v_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            KC1,
            MC,
            RAKE,
            WEAR,
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                default=0.8,
                default_reason="common for belt and gears",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "power_limit",
                "Power of the motor, to get the highest feed.",
                unit="kW",
                symbol="P_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cutting_force", "Main cutting force.", "N", "F_c"),
            Output("specific_force", "Specific cutting force at this feed.", "MPa", "k_c"),
            Output("torque", "Torque at the outside diameter.", "N*m", "M"),
            Output("power", "Power at the cutting edge.", "kW", "P"),
            Output("motor_power", "Power from the motor.", "kW", "P_m"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("removal_rate", "Volume removed per minute at the outside.", "cm**3/min", "Q"),
            Output("largest_feed", "Feed that uses the power limit.", "mm", "f_x"),
        ),
        formulas=(
            "k_c = k_c1·f^(−m_c)·(1 − γ/100)·K",
            "F_c = k_c·w·f",
            "M = F_c·D/2000",
            "P = F_c·v_c/60000",
            "P_m = P/η",
        ),
        assumptions=(
            "The edge is straight and square to the axis, so the chip is as thick as the feed and as wide as the blade.",
        ),
        limitations=(
            "The rubbing of the chip in the groove adds to the force in deep cuts; use the force factor.",
            "The bending of a long blade is not checked.",
        ),
        sources=(ISCAR,),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-2001",
            "mechanical/Y-2003",
        ),
        formula=_formula,
    )
)
