"""mechanical/Z-4210 — length of belt for a conveyor with take-up and splices."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LOOP

CALC_ID = "mechanical/Z-4210"


def _formula(v, ctx):
    centre, thick = v["centre_distance"], v["belt_thickness"] / 1000.0
    head, tail = v["head_diameter"] / 1000.0 + thick, v["tail_diameter"] / 1000.0 + thick
    if (head + tail) / 2.0 >= centre:
        raise CalcError("invalid_value", f"{CALC_ID}: the pulleys touch each other.", hint="Check the units.")
    tilt = math.asin((head - tail) / (2.0 * centre))
    length = 2.0 * centre * math.cos(tilt) + head * (math.pi / 2.0 + tilt) + tail * (math.pi / 2.0 - tilt)
    out = {"head_wrap": 180.0 + 2.0 * math.degrees(tilt), "tail_wrap": 180.0 - 2.0 * math.degrees(tilt)}
    loop = [v[n] for n in ("take_up_drop", "bend_diameter", "take_up_diameter")]
    if any(x is not None for x in loop):
        if None in loop:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the take-up needs take_up_drop, bend_diameter and take_up_diameter.",
                hint="Give all three.",
            )
        round_both = (loop[1] + loop[2]) / 1000.0 + 2.0 * thick
        out["take_up_length"] = 2.0 * loop[0] + (math.pi / 2.0 - 1.0) * round_both
        length += out["take_up_length"]
    out["endless_length"] = length
    out["order_length"] = length + v["splices"] * v["splice_allowance"] / 1000.0 + v["extra"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Length of belt for a conveyor with take-up and splices",
        version="1.0.0",
        summary="Endless length of a conveyor belt around head and tail pulleys of different size, with the loop of a gravity take-up, and the length to order with splices and spare.",
        keywords=(
            "conveyor belt length",
            "endless length",
            "belt order length",
            "take-up loop",
            "splice allowance",
            "输送带长度",
            "皮带长度",
            "订货长度",
            "重锤拉紧",
            "接头余量",
        ),
        inputs=(
            Param(
                "centre_distance",
                "Distance between head and tail pulley along the slope.",
                unit="m",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_diameter",
                "Diameter of the head pulley.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tail_diameter",
                "Diameter of the tail pulley.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_thickness", "Thickness of the belt.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "take_up_drop",
                "Height of the bend pulleys above the take-up pulley, axis to axis.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_diameter",
                "Diameter of the two bend pulleys.",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "take_up_diameter",
                "Diameter of the take-up pulley.",
                unit="mm",
                symbol="D_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "splices",
                "Number of splices.",
                symbol="n_s",
                required=False,
                default=1.0,
                default_reason="one splice",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "splice_allowance",
                "Belt used up by one splice, for example from mechanical/Z-4203.",
                unit="mm",
                symbol="L_v",
                required=False,
                default=0.0,
                default_reason="no overlap",
                hard_min=0.0,
            ),
            Param(
                "extra",
                "Spare length for sag, clamping and trimming.",
                unit="m",
                symbol="L_e",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("endless_length", "Endless length at the middle of the belt.", "m", "L"),
            Output("order_length", "Length to order.", "m", "L_o"),
            Output("take_up_length", "Length added by the take-up loop.", "m", "L_t"),
            Output("head_wrap", "Wrap at the head pulley.", "deg", "α_1"),
            Output("tail_wrap", "Wrap at the tail pulley.", "deg", "α_2"),
        ),
        formulas=(
            "sin β = (D_1 − D_2)/(2·C), D with t added",
            "L = 2·C·cos β + D_1·(π/2 + β) + D_2·(π/2 − β) + L_t",
            "L_t = 2·h + (π/2 − 1)·(D_b + D_t)",
            "L_o = L + n_s·L_v + L_e",
        ),
        assumptions=(
            "The strands are straight; sag between idlers is part of the spare length.",
            "The belt runs down from one bend pulley to the take-up pulley and straight up to the other, both strands upright.",
        ),
        limitations=(
            "Snub pulleys, trippers and curves in the line change the length by little; measure long or complex belts.",
            "Screw take-ups are counted by the centre distance at the shortest position plus the travel in use.",
        ),
        sources=(LOOP,),
        related=(
            "mechanical/Z-4209",
            "mechanical/Z-4203",
            "mechanical/Z-4301",
            "mechanical/M-6002",
        ),
        formula=_formula,
    )
)
