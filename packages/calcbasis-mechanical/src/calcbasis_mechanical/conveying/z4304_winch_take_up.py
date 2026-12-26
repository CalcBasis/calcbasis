"""mechanical/Z-4304 — winch take-up of a conveyor: rope pull, drum torque and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WINCH

CALC_ID = "mechanical/Z-4304"


def _formula(v, ctx):
    pull, rub, parts, eff = v["carriage_pull"], v["carriage_friction"], int(v["rope_parts"]), v["sheave_efficiency"]
    lead = eff ** int(v["guide_sheaves"])
    shares = sum(eff**k for k in range(parts))  # rope pulls in the parts over that of the first one
    hauling = (pull + rub) / (shares * lead)
    # paying out, the pull grows from the winch to the fixed end
    slack = max(0.0, pull - rub) * lead * eff ** (parts - 1) / shares
    out = {
        "pulling_force": hauling,
        "still_force": pull / parts,
        "paying_out_force": slack,
        "reeving_efficiency": lead * shares / parts,
    }
    if pull <= rub:
        ctx.warn(
            "carriage_stays", "The belt cannot pull the carriage back against its friction: the rope would go slack."
        )
    if v["breaking_force"] is not None:
        out["rope_safety"] = v["breaking_force"] / hauling
    if v["drum_diameter"] is not None:
        out["drum_torque"] = hauling * v["drum_diameter"] / 2000.0
    if v["carriage_speed"] is not None:
        rope = parts * v["carriage_speed"]
        if v["drum_diameter"] is not None:
            out["drum_speed"] = 1000.0 * rope / (math.pi * v["drum_diameter"])
        if v["drive_efficiency"] is not None:
            out["motor_power"] = hauling * rope / 60.0 / v["drive_efficiency"]
    if v["travel"] is not None:
        out["rope_travel"] = parts * v["travel"]
        if v["carriage_speed"] is not None:
            out["travel_time"] = v["travel"] / v["carriage_speed"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Winch take-up of a conveyor: rope pull, drum torque and power",
        version="1.0.0",
        summary="Rope pull of a winch that moves the take-up carriage through a rope in several parts, while pulling, holding and paying out, with rope safety, drum torque, motor power and the rope length to wind.",
        keywords=(
            "winch take-up",
            "automatic take-up",
            "rope pull",
            "tensioning winch",
            "reeving",
            "绞车拉紧",
            "自动拉紧",
            "钢丝绳拉力",
            "滑轮组",
            "卷筒力矩",
        ),
        inputs=(
            Param(
                "carriage_pull",
                "Force on the carriage: sum of the belt tensions at the take-up pulley.",
                unit="kN",
                symbol="F_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carriage_friction",
                "Force to move the carriage without the belt.",
                unit="kN",
                symbol="F_g",
                required=False,
                default=0.0,
                default_reason="friction left out",
                hard_min=0.0,
            ),
            Param(
                "rope_parts",
                "Rope parts that pull on the carriage.",
                symbol="i",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param(
                "guide_sheaves",
                "Further sheaves between the carriage and the winch.",
                symbol="n_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=20.0,
                whole=True,
            ),
            Param(
                "sheave_efficiency",
                "Efficiency of one sheave.",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "breaking_force",
                "Least breaking force of the rope.",
                unit="kN",
                symbol="F_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drum_diameter",
                "Diameter of the drum to the middle of the rope.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carriage_speed",
                "Speed of the carriage.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of winch gear and motor.",
                symbol="η_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "travel",
                "Travel of the carriage.",
                unit="m",
                symbol="X",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pulling_force", "Rope pull at the winch while it tensions the belt.", "kN", "S_z"),
            Output("still_force", "Rope pull without friction, evenly shared.", "kN", "S_0"),
            Output("paying_out_force", "Rope pull at the winch while it lets the carriage go.", "kN", "S_n"),
            Output("reeving_efficiency", "Efficiency of the whole reeving.", "1", "η_f"),
            Output("rope_safety", "Breaking force over the greatest rope pull.", "1", "S_R"),
            Output("drum_torque", "Torque of the drum while tensioning.", "kN*m", "T_D"),
            Output("drum_speed", "Speed of the drum.", "rpm", "n_D"),
            Output("motor_power", "Power of the motor.", "kW", "P"),
            Output("rope_travel", "Rope to wind for the travel.", "m", "l_S"),
            Output("travel_time", "Time for the travel.", "min", "t_X"),
        ),
        formulas=(
            "S_0 = F_T/i, S_z = (F_T + F_g)/(i·η_f)",
            "η_f = η_s^n_s·(1 − η_s^i)/(i·(1 − η_s))",
            "S_n = (F_T − F_g)·η_s^(n_s + i − 1)·(1 − η_s)/(1 − η_s^i)",
            "T_D = S_z·D/2000, P = S_z·i·v_c/(60·η_w)",
        ),
        assumptions=(
            "The winch pulls at one end of the rope, the other end is fixed.",
            "Every sheave loses the same share, whichever way the rope runs.",
        ),
        limitations=(
            "Stiff ropes on small sheaves lose more. The efficiency must include this.",
            "The needed rope safety depends on the rules for winches where the conveyor stands.",
        ),
        sources=(WINCH,),
        related=(
            "mechanical/Z-4301",
            "mechanical/Z-4303",
            "mechanical/M-6403",
            "mechanical/M-6407",
        ),
        formula=_formula,
    )
)
