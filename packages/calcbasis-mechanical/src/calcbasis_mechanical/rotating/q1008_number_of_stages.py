"""mechanical/Q-1008 — number of stages of a pump or fan."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STAGE_LIMITS, G, scope_error

CALC_ID = "mechanical/Q-1008"


def _formula(v, ctx):
    flow = v["flow"] / 3600.0
    turns = v["speed"] / 60.0
    limit = v["largest_tip_speed"]
    if v["largest_diameter"] is not None:
        limit = min(limit, math.pi * v["largest_diameter"] / 1000.0 * turns)
    by_shape = v["head"] * (v["least_specific_speed"] / (v["speed"] * math.sqrt(flow))) ** (4.0 / 3.0)
    by_speed = G * v["head"] / (v["head_coefficient"] * limit**2)
    if max(by_shape, by_speed) > 1000.0:
        raise scope_error(
            CALC_ID, "more than 1000 stages would be needed.", "Raise the speed or use a displacement machine."
        )
    first, second = (max(1, math.ceil(x * (1.0 - 1e-12))) for x in (by_shape, by_speed))
    stages = max(first, second)
    head = v["head"] / stages
    tip = math.sqrt(G * head / v["head_coefficient"])
    if stages > 15:
        ctx.warn(
            "many_stages", "More than 15 stages make a long shaft: check a higher speed or two machines in series."
        )
    return {
        "stages": stages,
        "stages_specific_speed": first,
        "stages_tip_speed": second,
        "stage_head": head,
        "stage_specific_speed": v["speed"] * math.sqrt(flow) / head**0.75,
        "tip_speed": tip,
        "impeller_diameter": 1000.0 * tip / (math.pi * turns),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of stages of a pump or fan",
        version="1.0.0",
        summary="Number of stages that a pump or fan needs for its head at a given speed, from the least specific speed of a stage, the largest tip speed and the largest impeller, with the head, the specific speed and the impeller diameter of a stage.",
        keywords=(
            "number of stages",
            "multistage pump",
            "multistage fan",
            "head per stage",
            "specific speed per stage",
            "high head pump",
            "级数",
            "多级泵",
            "多级风机",
            "单级扬程",
            "级比转速",
            "高扬程",
        ),
        inputs=(
            Param(
                "flow",
                "Flow through one impeller inlet; for a double suction impeller enter half the flow.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Total head of the machine, in metres of the fluid.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "least_specific_speed",
                "Least specific speed of a stage, from n in rpm, Q in m³/s and H in m. Below it the efficiency becomes poor.",
                symbol="n_q,min",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "head_coefficient",
                "Head of a stage times g over the square of the tip speed.",
                symbol="ψ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "largest_tip_speed",
                "Largest tip speed that material, wear or noise allows.",
                unit="m/s",
                symbol="u_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=700.0,
            ),
            Param(
                "largest_diameter",
                "Largest impeller that fits.",
                unit="mm",
                symbol="D_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stages", "Number of stages.", "1", "i"),
            Output("stages_specific_speed", "Stages that the specific speed asks for.", "1", "i_1"),
            Output("stages_tip_speed", "Stages that the tip speed and the diameter ask for.", "1", "i_2"),
            Output("stage_head", "Head of a stage.", "m", "H_s"),
            Output("stage_specific_speed", "Specific speed of a stage.", "1", "n_q"),
            Output("tip_speed", "Tip speed.", "m/s", "u"),
            Output("impeller_diameter", "Impeller diameter.", "mm", "D"),
        ),
        formulas=(
            "i_1 = ⌈H·(n_q,min/(n·√Q))^(4/3)⌉",
            "i_2 = ⌈g·H/(ψ·u²)⌉, u = min(u_max, π·D_max·n)",
            "i = max(i_1, i_2), H_s = H/i, n_q = n·√Q/H_s^0.75",
            "u = √(g·H_s/ψ), D = u/(π·n)",
        ),
        assumptions=(
            "All stages are alike and share the head equally.",
            "The density changes little through the machine.",
        ),
        limitations=(
            "The first stage may need a special impeller for the suction; check its NPSH apart.",
            "The largest stage number is set by the critical speed of the shaft and by the makers' casings.",
            "For gas compressed by more than a few per cent use the choice of a centrifugal compressor.",
        ),
        sources=(STAGE_LIMITS,),
        related=(
            "mechanical/Q-1001",
            "mechanical/Q-1006",
            "mechanical/Q-7101",
        ),
        formula=_formula,
    )
)
