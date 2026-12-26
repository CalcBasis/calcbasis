"""mechanical/Y-3204 — electrode wear and number of electrodes in EDM."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ELECTRODES, many, scope_error

CALC_ID = "mechanical/Y-3204"


def _formula(v, ctx):
    wear, depth = v["relative_wear"] / 100.0, v["depth"]
    if v["allowed_error"] >= depth:
        raise scope_error(CALC_ID, "the error allowed is as large as the depth.", "Give the error in the right unit.")
    number = max(1, many(CALC_ID, math.log(v["allowed_error"] / depth) / math.log(wear), "electrodes"))
    left = wear**number
    worn = sum(wear**k for k in range(1, number + 1)) * depth if number < 10000 else wear * depth / (1.0 - wear)
    if number > 4:
        ctx.warn(
            "many_electrodes", "Many electrodes are needed: use settings with less wear or feed the electrode deeper."
        )
    out = {
        "electrodes": number,
        "remaining_error": 1000.0 * depth * left,
        "first_error": depth * wear,
        "worn_length": worn,
    }
    if v["front_area"] is not None:
        out["worn_volume"] = v["front_area"] * worn / 10.0
        if v["removal_rate"] is not None:
            out["time"] = 100.0 * v["front_area"] * depth * (1.0 - left) / v["removal_rate"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrode wear and number of electrodes in EDM",
        version="1.0.0",
        summary="Depth that is left after each fresh electrode in die sinking from the relative wear, the number of electrodes for an allowed error, and the volume and length of electrode used.",
        keywords=(
            "EDM electrode wear",
            "die sinking",
            "number of electrodes",
            "relative wear",
            "electrode length",
            "电火花",
            "电极损耗",
            "电极数量",
            "损耗比",
        ),
        inputs=(
            Param("depth", "Depth of the cavity.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "relative_wear",
                "Length worn off the electrode over the depth it cuts.",
                unit="percent",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.0,
            ),
            Param(
                "allowed_error",
                "Error of the depth allowed.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "front_area",
                "Area of the electrode front.",
                unit="cm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_rate",
                "Metal removed per minute, for the time.",
                unit="mm**3/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("electrodes", "Number of electrodes.", "1", "i"),
            Output("remaining_error", "Error left by the last one.", "um", "δ_r"),
            Output("first_error", "Error left by the first one.", "mm", "δ_1"),
            Output("worn_length", "Length worn off all of them together.", "mm", "l_v"),
            Output("worn_volume", "Volume worn off all of them together.", "cm**3", "V_v"),
            Output("time", "Time to remove the metal.", "min", "t"),
        ),
        formulas=(
            "δ_k = w^k·h",
            "i = ⌈ln(δ/h)/ln w⌉",
            "l_v = w·h·(1 − w^i)/(1 − w)",
            "t = A·h·(1 − w^i)/Q",
        ),
        assumptions=(
            "Each electrode is fed to the full depth, and the front wears evenly.",
            "Every electrode has the same relative wear.",
        ),
        limitations=(
            "Corners and thin ribs wear faster than flat fronts; use the wear of the finest detail.",
            "A through hole or a plain front can be fed deeper instead, with one electrode.",
        ),
        sources=(ELECTRODES,),
        related=(
            "mechanical/Y-3201",
            "mechanical/Y-3203",
        ),
        formula=_formula,
    )
)
