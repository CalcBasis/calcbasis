"""mechanical/Y-4005 — spindle speeds that avoid chatter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOTH_PASS, many

CALC_ID = "mechanical/Y-4005"


def _formula(v, ctx):
    top = 60.0 * v["frequency"] / v["teeth"]  # one wave between two teeth
    first = many(CALC_ID, top / v["highest_speed"], "waves")
    if first > 10:
        ctx.warn(
            "many_waves", "More than ten waves fit between two teeth: these speeds gain little; cut slower or stiffer."
        )
    out = {"best_speed": top / first, "best_waves": first, "next_speed": top / (first + 1.0)}
    if v["present_speed"] is not None:
        waves = top / v["present_speed"]
        slower = many(CALC_ID, waves, "waves")
        out["tooth_frequency"] = v["teeth"] * v["present_speed"] / 60.0
        out["waves"] = waves
        out["phase"] = 360.0 * max(0.0, waves - (slower if abs(waves - slower) < 1e-9 * waves else math.floor(waves)))
        out["slower_speed"] = top / slower
        if slower > 1:
            out["faster_speed"] = top / (slower - 1.0)
            if out["faster_speed"] > v["highest_speed"] * (1.0 + 1e-9):
                ctx.warn("above_highest_speed", "The next faster stable speed lies above the highest speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spindle speeds that avoid chatter",
        version="1.0.1",
        summary="Spindle speeds at which whole numbers of vibration waves fit between two teeth, from the chatter or natural frequency: the best one below the limit of the spindle and those next to a wanted speed.",
        keywords=(
            "chatter",
            "stability lobes",
            "spindle speed",
            "tooth passing frequency",
            "sweet spot",
            "颤振",
            "稳定性叶瓣",
            "齿通过频率",
            "主轴转速",
        ),
        inputs=(
            Param(
                "frequency",
                "Natural frequency of the tool, or chatter frequency heard.",
                unit="Hz",
                symbol="f_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("teeth", "Teeth of the cutter.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "highest_speed",
                "Highest spindle speed that may be used.",
                unit="rpm",
                symbol="n_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "present_speed",
                "Present or wanted spindle speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("best_speed", "Highest stable speed within the limit.", "rpm", "n_b"),
            Output("best_waves", "Waves between two teeth at this speed.", "1", "k_b"),
            Output("next_speed", "Next stable speed below it.", "rpm", "n_2"),
            Output("tooth_frequency", "Tooth passing frequency now.", "Hz", "f_t"),
            Output("waves", "Waves between two teeth now.", "1", "k"),
            Output("phase", "Phase between the waves of two teeth now.", "deg", "ε"),
            Output("faster_speed", "Next stable speed above the present one.", "rpm", "n_u"),
            Output("slower_speed", "Next stable speed at or below the present one.", "rpm", "n_l"),
        ),
        formulas=(
            "n_k = 60·f_n/(k·z), k = 1, 2, 3 …",
            "k_b = ⌈60·f_n/(z·n_x)⌉",
            "f_t = z·n/60, k = f_n/f_t",
            "ε = 360°·(k − ⌊k⌋)",
        ),
        assumptions=("One way of vibrating of tool or work governs, and the teeth are evenly spaced.",),
        limitations=(
            "Chatter rings somewhat above the natural frequency, so the best speed lies a few percent off; try nearby speeds.",
            "At one wave per tooth the forced vibration is strongest: watch the surface of finishing cuts.",
        ),
        sources=(TOOTH_PASS,),
        related=(
            "mechanical/Y-4004",
            "mechanical/Y-4001",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)
