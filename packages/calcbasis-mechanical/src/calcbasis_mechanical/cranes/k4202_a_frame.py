"""mechanical/K-4202 — bar forces of a crane gantry (A-frame)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-4202"


def _formula(v, ctx):
    front, rear, top = v["front_foot"], v["rear_foot"], v["top_position"]
    height = v["height"]
    if front - rear < 1e-6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the front foot must lie in front of the rear foot.",
            hint="Positions count from the slew axis, positive to the boom. Positions behind it are negative.",
        )
    down = math.radians(v["rope_angle"])
    pull = v["luffing_pull"]
    rope = pull / (v["rope_parts"] * v["reeving_efficiency"]) if v["rope_parts"] is not None else 0.0
    if v["rope_parts"] is not None and v["winch_position"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: rope_parts needs winch_position.",
            hint="Enter where the luffing winch stands, so that the page knows the direction of its rope.",
        )
    forces = [pull * math.cos(down), -pull * math.sin(down)]
    if rope > 0.0:
        lead = (v["winch_position"] - top, -height)
        size = math.hypot(*lead)
        forces = [forces[0] + rope * lead[0] / size, forces[1] + rope * lead[1] / size]
    # Compression positive: a bar pushes the head away from its foot.
    bars = [((top - x) / math.hypot(top - x, height), height / math.hypot(top - x, height)) for x in (front, rear)]
    area = bars[0][0] * bars[1][1] - bars[1][0] * bars[0][1]
    load = (-forces[0], -forces[1])
    strut = (load[0] * bars[1][1] - load[1] * bars[1][0]) / area
    stay = (bars[0][0] * load[1] - bars[0][1] * load[0]) / area
    return {
        "front_force": strut,
        "rear_force": -stay,
        "winch_rope_pull": rope if v["rope_parts"] is not None else None,
        "front_foot_down": strut * bars[0][1],
        "rear_foot_up": -stay * bars[1][1],
        "front_length": math.hypot(top - front, height),
        "rear_length": math.hypot(top - rear, height),
        "head_horizontal": forces[0],
        "head_vertical": -forces[1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane A-frame: strut and back stay forces",
        version="1.0.0",
        summary="Compression in the front strut and tension in the back stay of the A-frame of a crane from the pull of the luffing ropes, with the rope that leads to the luffing winch, and the loads on both feet.",
        keywords=(
            "crane A-frame force",
            "crane gantry back stay",
            "luffing rope A-frame strut",
            "boom hoist reeving pull",
            "人字架 内力",
            "变幅滑轮组 拉力",
            "人字架 后拉杆",
        ),
        inputs=(
            positive("luffing_pull", "Pull of all parts of the luffing ropes toward the boom.", "kN", "T"),
            Param(
                "rope_angle",
                "Luffing ropes below the horizontal at the head of the A-frame. Negative if they rise to the boom.",
                unit="deg",
                symbol="δ",
                hard_min=-89.0,
                hard_max=89.0,
            ),
            positive("height", "Head of the A-frame above its feet.", "m", "h"),
            Param("top_position", "Head, from the slew axis, positive to the boom.", unit="m", symbol="x_t"),
            Param("front_foot", "Foot of the front strut, from the slew axis.", unit="m", symbol="x_f"),
            Param(
                "rear_foot", "Foot of the back stay, from the slew axis. Negative behind it.", unit="m", symbol="x_r"
            ),
            Param(
                "rope_parts",
                "Parts of the luffing rope between A-frame and boom. Empty: the rope to the winch is not counted.",
                unit="1",
                symbol="n",
                required=False,
                hard_min=1,
                hard_max=60,
                whole=True,
            ),
            Param(
                "reeving_efficiency",
                "Efficiency of the luffing sheaves.",
                unit="1",
                symbol="η",
                default=1.0,
                default_reason="no friction",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "winch_position",
                "Luffing winch at the level of the feet, from the slew axis.",
                unit="m",
                symbol="x_w",
                required=False,
            ),
        ),
        outputs=(
            Output("front_force", "Force in the front strut, compression positive.", "kN", "D"),
            Output("rear_force", "Force in the back stay, tension positive.", "kN", "Z"),
            Output("winch_rope_pull", "Pull of the rope to the winch.", "kN", "S_w"),
            Output("front_foot_down", "Load of the front foot on the turntable, down.", "kN", "V_f"),
            Output("rear_foot_up", "Pull of the back stay on the turntable, up.", "kN", "V_r"),
            Output("front_length", "Length of the front strut.", "m", "l_f"),
            Output("rear_length", "Length of the back stay.", "m", "l_r"),
            Output("head_horizontal", "Horizontal force on the head, to the boom.", "kN", "H"),
            Output("head_vertical", "Vertical force on the head, down.", "kN", "V"),
        ),
        formulas=(
            "S_w = T/(n·η), l_w = √((x_w − x_t)² + h²)",
            "H = T·cos δ + S_w·(x_w − x_t)/l_w, V = T·sin δ + S_w·h/l_w",
            "l_f = √((x_t − x_f)² + h²), l_r = √((x_t − x_r)² + h²)",
            "D = l_f·(V·(x_t − x_r) + H·h)/(h·(x_f − x_r))",
            "Z = l_r·(V·(x_t − x_f) + H·h)/(h·(x_f − x_r))",
            "V_f = D·h/l_f, V_r = Z·h/l_r",
        ),
        assumptions=(
            "Both bars are hinged at their ends and meet in one point at the head. All ropes act there.",
            "Without friction the rope to the winch has the same pull as one part of the reeving.",
        ),
        limitations=(
            "Forces of the whole frame. Divide them by the number of planes, and add side loads.",
            "The hoist rope is not included if it runs over the A-frame.",
            "Strength of the bars, buckling of the strut and the pins are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-2401"),
        formula=_formula,
    )
)
