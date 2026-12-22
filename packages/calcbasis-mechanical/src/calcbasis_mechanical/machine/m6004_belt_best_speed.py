"""mechanical/M-6004 — belt speed at which a friction belt carries most power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._drive import EYTELWEIN, FRICTION, positive, tension_ratio

CALC_ID = "mechanical/M-6004"


def _formula(v, ctx):
    _, ratio = tension_ratio(v)
    limit, mass = v["allowable_tension"], v["mass_per_length"]
    share = 1.0 - 1.0 / ratio
    end = math.sqrt(limit / mass)
    best = end / math.sqrt(3.0)
    out = {
        "best_speed": best,
        "largest_power": 2.0 / 3.0 * limit * share * best / 1000.0,
        "limiting_speed": end,
        "tension_ratio": ratio,
    }
    speed = v["belt_speed"]
    if speed is not None:
        centrifugal = mass * speed**2
        out["centrifugal_tension"] = centrifugal
        out["power_at_speed"] = max(0.0, limit - centrifugal) * share * speed / 1000.0
        if speed > best * (1.0 + 1e-9):
            ctx.warn(
                "above_best_speed",
                f"Above {best:.4g} m/s the centrifugal force takes away more than the speed brings; a slower belt would "
                "carry more power.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best belt speed and centrifugal tension",
        version="1.0.0",
        summary=(
            "Speed at which a flat belt or V-belt with a given allowable tension transmits most power, that power, and "
            "the speed at which centrifugal force uses up the whole tension."
        ),
        keywords=(
            "best belt speed",
            "optimum belt speed",
            "centrifugal tension",
            "maximum belt power",
            "belt speed limit",
            "最佳带速",
            "离心拉力",
            "最大功率",
            "极限带速",
            "带传动",
        ),
        inputs=(
            positive("allowable_tension", "Largest tension the belt may carry.", "N", "T_zul"),
            positive("mass_per_length", "Mass of the belt per length.", "kg/m", "q"),
            *FRICTION,
            positive("belt_speed", "Speed of the belt to check.", "m/s", "v", required=False),
        ),
        outputs=(
            Output("best_speed", "Speed with the largest power.", "m/s", "v_opt"),
            Output("largest_power", "Power at that speed.", "kW", "P_opt"),
            Output("limiting_speed", "Speed at which no power is left.", "m/s", "v_0"),
            Output("centrifugal_tension", "Centrifugal tension at the given speed.", "N", "T_c"),
            Output("power_at_speed", "Largest power at the given speed.", "kW", "P_v"),
            Output("tension_ratio", "Ratio of the tensions without the centrifugal share.", "1", "m"),
        ),
        formulas=(
            "P_v = (T_zul − q·v²)·(1 − 1/m)·v, m = e^(μ'·β)",
            "dP/dv = 0: v_opt = √[T_zul/(3·q)]",
            "P_opt = 2/3·T_zul·(1 − 1/m)·v_opt",
            "v_0 = √(T_zul/q)",
            "T_c = q·v²",
        ),
        assumptions=(
            "The allowable tension does not depend on the speed.",
            "The friction coefficient stays the same at all speeds.",
        ),
        limitations=(
            "Bending over the pulleys costs part of the allowable tension; take it off before.",
            "The speed limit of the pulleys and of the belt maker may be lower.",
            "The life of the belt falls as it passes the pulleys more often.",
        ),
        sources=(EYTELWEIN,),
        related=("mechanical/M-6003", "mechanical/M-6005"),
        formula=_formula,
    )
)
