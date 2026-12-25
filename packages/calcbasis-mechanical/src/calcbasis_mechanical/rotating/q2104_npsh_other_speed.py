"""mechanical/Q-2104 — nPSH a pump needs at another speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SPEED_CHANGE, scope_error

CALC_ID = "mechanical/Q-2104"


US_UNITS = math.sqrt(3600.0 * 1000.0 / (60.0 * 3.785411784)) * 0.3048**0.75  # gpm per m³/s under the root, ft per m


def _formula(v, ctx):
    speed, npsh, power = v["speed"], v["npsh"], v["exponent"]
    eye = v["flow"] / 3600.0 / (2.0 if v["suction"] == "double" else 1.0)
    number = speed * math.sqrt(eye) / npsh**0.75
    out = {
        "suction_specific_speed": number,
        "corrected_specific_speed": number / math.sqrt(1.0 - v["hub_ratio"] ** 2),
        "us_specific_speed": number * US_UNITS,
    }
    have = v["npsh_available"]
    if v["new_speed"] is not None:
        ratio = v["new_speed"] / speed
        if not 0.1 <= ratio <= 10.0:
            raise scope_error(CALC_ID, "the speeds differ by more than ten times.", "Check speed and new_speed.")
        out["new_flow"] = v["flow"] * ratio
        out["new_npsh"] = npsh * ratio**power
        if have is not None and out["new_npsh"] > have * (1.0 + 1e-9):
            ctx.warn("cavitation", "The pump needs more NPSH at the new speed than the system gives.")
    if have is not None:
        out["largest_speed"] = speed * (have / npsh) ** (1.0 / power)
        out["largest_speed_same_flow"] = number * have**0.75 / math.sqrt(eye)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="NPSH a pump needs at another speed",
        version="1.0.0",
        summary="NPSH that a pump needs after its speed is changed, with the flow that belongs to it, the suction specific speed, its value corrected for the hub, and the largest speed that an available NPSH allows.",
        keywords=(
            "NPSH required",
            "speed change",
            "affinity laws",
            "suction specific speed",
            "variable speed pump",
            "cavitation",
            "必需汽蚀余量",
            "变速",
            "相似定律",
            "汽蚀比转速",
            "变频水泵",
            "最高转速",
        ),
        inputs=(
            Param(
                "flow",
                "Flow at the known point, for the whole pump.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed at the known point.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "npsh",
                "NPSH that the pump needs there.",
                unit="m",
                symbol="NPSH",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "new_speed",
                "New speed.",
                unit="rpm",
                symbol="n_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "npsh_available",
                "NPSH that the system gives.",
                unit="m",
                symbol="NPSH_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exponent",
                "Power of the speed with which the NPSH changes.",
                symbol="x",
                required=False,
                default=2.0,
                default_reason="similar flow",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "suction",
                "Single or double suction impeller.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="one eye takes the whole flow",
            ),
            Param(
                "hub_ratio",
                "Hub over tip diameter at the inlet.",
                symbol="ν",
                required=False,
                default=0.0,
                default_reason="no hub in the eye",
                hard_min=0.0,
                hard_max=0.9,
            ),
        ),
        outputs=(
            Output(
                "suction_specific_speed",
                "Suction specific speed n·√q/NPSH^0.75 with rpm, m³/s and m, for one eye.",
                "1",
                "S",
            ),
            Output("corrected_specific_speed", "The same for an inlet without a hub.", "1", "S_c"),
            Output("us_specific_speed", "Suction specific speed with rpm, US gpm and ft.", "1", "S_US"),
            Output("new_flow", "Flow of the similar point at the new speed.", "m**3/h", "Q_2"),
            Output("new_npsh", "NPSH needed at the new speed and flow.", "m", "NPSH_2"),
            Output(
                "largest_speed",
                "Largest speed for the NPSH of the system when the flow rises with the speed.",
                "rpm",
                "n_m",
            ),
            Output(
                "largest_speed_same_flow",
                "Largest speed for a pump with the same suction specific speed built for the same flow.",
                "rpm",
                "n_c",
            ),
        ),
        formulas=(
            "Q_2 = Q·n_2/n, NPSH_2 = NPSH·(n_2/n)^x",
            "S = n·√q/NPSH^0.75, S_c = S/√(1 − ν²)",
            "n_m = n·(NPSH_a/NPSH)^(1/x), n_c = S·NPSH_a^0.75/√q",
        ),
        assumptions=(
            "The flow pattern at the inlet stays similar, so the flow changes with the speed.",
            "The liquid and its temperature stay the same.",
        ),
        limitations=(
            "The result holds for the similar point only; at another flow read the NPSH curve first and then convert.",
            "Gas in the liquid and the cooling of the vapour bubbles upset the square law; use an exponent from tests when there is one.",
            "The NPSH for 3 % loss of head does not protect against erosion: add a margin.",
        ),
        sources=(SPEED_CHANGE,),
        related=(
            "mechanical/Q-2102",
            "mechanical/Q-2108",
            "mechanical/P-340",
        ),
        formula=_formula,
    )
)
