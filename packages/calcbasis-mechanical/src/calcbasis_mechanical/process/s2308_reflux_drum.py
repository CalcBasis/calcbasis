"""mechanical/S-2308 — reflux drum of a distillation column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import HOLDUP_RULES, positive, share

CALC_ID = "mechanical/S-2308"


def _formula(v, ctx):
    flow = v["distillate_flow"] * (1.0 + v["reflux_ratio"])
    volume = flow / 60.0 * v["holdup_time"] / v["filled_share"]
    d = v["diameter"]
    if d is None:
        d = (4.0 * volume / (math.pi * v["length_ratio"])) ** (1.0 / 3.0)
    else:
        d = d / 1000.0
    length = 4.0 * volume / (math.pi * d**2) if v["length"] is None else v["length"]
    if v["length"] is not None and v["diameter"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: diameter is needed with the length of an existing drum.",
            hint="Give both, or neither.",
        )
    held = math.pi * d**2 / 4.0 * length * v["filled_share"]
    out = {
        "reflux_flow": v["distillate_flow"] * v["reflux_ratio"],
        "total_flow": flow,
        "liquid_volume": flow / 60.0 * v["holdup_time"],
        "drum_volume": volume,
        "diameter": d * 1000.0,
        "drum_length": length,
        "ratio": length / d,
        "drum_time": held / flow * 60.0,
        "reflux_time": held / (v["distillate_flow"] * v["reflux_ratio"]) * 60.0,
    }
    if out["drum_time"] < v["holdup_time"] * (1.0 - 1e-9):
        ctx.warn("short_time", "The drum holds the liquid for a shorter time than asked for.")
    if not 2.5 * (1.0 - 1e-9) <= out["ratio"] <= 5.0 * (1.0 + 1e-9):
        ctx.warn("unusual_shape", "Drums are usually 2.5 to 5 diameters long.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reflux drum of a distillation column",
        version="1.0.0",
        summary=(
            "Volume, diameter and length of the drum that collects the condensate of a column, from the "
            "distillate flow, the reflux ratio and the hold-up time. Checks an existing drum as well."
        ),
        keywords=(
            "reflux drum sizing",
            "overhead accumulator",
            "distillate receiver",
            "reflux accumulator hold-up",
            "condensate drum column",
            "回流罐",
            "塔顶回流罐",
            "馏出液受槽",
            "回流罐容积",
            "停留时间5分钟",
        ),
        inputs=(
            positive("distillate_flow", "Liquid distillate that leaves as product.", "m**3/h", "Q_d"),
            positive("reflux_ratio", "Reflux over distillate.", "1", "R"),
            positive(
                "holdup_time",
                "Time for which the liquid lasts at the normal level.",
                "min",
                "t",
                required=False,
                default=5,
                default_reason="usual value for reflux drums",
            ),
            share(
                "filled_share",
                "Share of the drum that is full at the normal level.",
                "x_f",
                required=False,
                default=0.5,
                default_reason="half full",
            ),
            positive(
                "length_ratio",
                "Length over diameter, used without a diameter.",
                "1",
                "x_D",
                required=False,
                default=3.0,
                default_reason="usual value",
            ),
            positive("diameter", "Inside diameter, if it is fixed.", "mm", "D_g", required=False),
            positive("length", "Length between the seams of an existing drum.", "m", "L_g", required=False),
        ),
        outputs=(
            Output("reflux_flow", "Reflux back to the column.", "m**3/h", "Q_r"),
            Output("total_flow", "Condensate into the drum.", "m**3/h", "Q"),
            Output("liquid_volume", "Liquid that the hold-up time asks for.", "m**3", "V_l"),
            Output("drum_volume", "Volume of the shell that the hold-up time asks for.", "m**3", "V"),
            Output("diameter", "Inside diameter.", "mm", "D"),
            Output("drum_length", "Length between the seams.", "m", "L"),
            Output("ratio", "Length over diameter.", "1", "x_L"),
            Output("drum_time", "Hold-up time of the drum for product and reflux.", "min", "t_d"),
            Output("reflux_time", "Time for which the reflux alone can go on when the condensate stops.", "min", "t_r"),
        ),
        formulas=(
            "Q_r = R·Q_d, Q = (1 + R)·Q_d",
            "V_l = Q·t, V = V_l/x_f",
            "D = [4·V/(π·x_D)]^(1/3), or D = D_g",
            "L = 4·V/(π·D²), or L = L_g; x_L = L/D",
            "t_d = π·D²·L·x_f/(4·Q), t_r = π·D²·L·x_f/(4·Q_r)",
        ),
        assumptions=(
            ("Only the shell counts; the heads are a reserve."),
            ("All vapour is condensed. For a partial condenser check the gas space with mechanical/S-2102."),
        ),
        limitations=(
            (
                "The hold-up time is a rule of thumb. Look also at the control of the column and at the unit that "
                "takes the product."
            ),
            ("A second liquid such as water needs a boot, see mechanical/S-1206."),
        ),
        sources=(HOLDUP_RULES,),
        related=(
            "mechanical/S-1103",
            "mechanical/S-4011",
            "mechanical/S-1206",
            "mechanical/S-2102",
        ),
        formula=_formula,
    )
)
