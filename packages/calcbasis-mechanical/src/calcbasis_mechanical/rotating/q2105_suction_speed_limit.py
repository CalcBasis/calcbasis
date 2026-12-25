"""mechanical/Q-2105 — largest pump speed from the suction specific speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SIMILARITY, scope_error

CALC_ID = "mechanical/Q-2105"


def _formula(v, ctx):
    root = math.sqrt(v["flow"] / 3600.0 / v["inlets"])
    head = v["available_suction_head"] / v["reserve"]
    limit = v["suction_specific_speed"]
    top = limit * head**0.75 / root
    out = {"largest_speed": top}
    if v["frequency"] is not None:
        turning = 120.0 * v["frequency"] * (1.0 - v["slip"])
        pairs = max(1, math.ceil(turning / top / 2.0 - 1e-9))
        if pairs > 50:
            raise scope_error(
                CALC_ID,
                "a motor would need more than 100 poles.",
                "Raise the suction head or split the flow over more pumps.",
            )
        out["least_poles"] = 2.0 * pairs
        out["motor_speed"] = turning / (2.0 * pairs)
        out["specific_speed_at_motor_speed"] = out["motor_speed"] * root / head**0.75
        if pairs > 6:
            ctx.warn(
                "slow_motor",
                "Motors with more than 12 poles are rare: a gear, a booster or more suction head may cost less.",
            )
    if v["speed"] is not None:
        out["needed_suction_head"] = v["reserve"] * (v["speed"] * root / limit) ** (4.0 / 3.0)
        out["specific_speed_at_speed"] = v["speed"] * root / head**0.75
        if out["needed_suction_head"] > v["available_suction_head"] * (1.0 + 1e-12):
            ctx.warn("cavitation", "At the speed to check the suction head on offer is too small for this limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Largest pump speed from the suction specific speed",
        version="1.0.0",
        summary="Highest speed at which a pump can run with the suction head on offer when its suction specific speed must stay below a limit, the synchronous speed that fits, and the suction head that a given speed needs.",
        keywords=(
            "maximum pump speed NPSH",
            "suction specific speed limit",
            "pump speed selection",
            "number of poles pump motor",
            "泵最高转速",
            "汽蚀比转速限值",
            "允许转速",
            "吸入比转速",
        ),
        inputs=(
            Param(
                "flow",
                "Flow at the best efficiency point.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "available_suction_head",
                "Net positive suction head on offer.",
                unit="m",
                symbol="NPSH_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_specific_speed",
                "Limit of the suction specific speed with rpm, m³/s and m, per impeller eye.",
                symbol="S",
                hard_min=1.0,
            ),
            Param(
                "reserve",
                "Suction head on offer over the one that the pump needs.",
                symbol="k_N",
                required=False,
                default=1.0,
                default_reason="no reserve",
                hard_min=1.0,
            ),
            Param(
                "inlets",
                "Impeller eyes side by side: 2 for a double suction impeller.",
                symbol="z",
                required=False,
                default=1,
                default_reason="single suction",
                hard_min=1.0,
                whole=True,
                hard_max=2.0,
            ),
            Param(
                "frequency",
                "Frequency of the mains, for a motor without converter.",
                unit="Hz",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip",
                "Slip of the motor.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="synchronous speed",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param(
                "speed",
                "Speed to check.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("largest_speed", "Largest speed within the limit.", "rpm", "N_max"),
            Output("least_poles", "Least number of poles of a motor that stays below it.", "1", "2p"),
            Output("motor_speed", "Speed of that motor.", "rpm", "N_m"),
            Output("specific_speed_at_motor_speed", "Suction specific speed that this speed asks for.", "1", "S_m"),
            Output("needed_suction_head", "Suction head that must be on offer at the speed to check.", "m", "NPSH_n"),
            Output("specific_speed_at_speed", "Suction specific speed that the speed to check asks for.", "1", "S_N"),
        ),
        formulas=(
            "N_max = S·(NPSH_a/k_N)^0.75/√(Q/z)",
            "N_m = 120·f/(2p)·(1 − s) ≤ N_max",
            "NPSH_n = k_N·[N·√(Q/z)/S]^(4/3)",
        ),
        assumptions=(
            "The suction specific speed belongs to the flow of the best efficiency point.",
            "The need for suction head follows the similarity laws.",
        ),
        limitations=(
            "The limit is a matter of experience and of the buyer's rules; it is not given here.",
            "A high suction specific speed narrows the range of steady flow; see the maker's least flow.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-340",
            "mechanical/P-337",
            "mechanical/Q-1005",
        ),
        formula=_formula,
    )
)
