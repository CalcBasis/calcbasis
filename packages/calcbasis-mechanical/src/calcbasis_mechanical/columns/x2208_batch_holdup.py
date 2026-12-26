"""mechanical/X-2208 — batch column with hold-up."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._batch import BATCH, VOLATILITY
from ._common import bisect, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2208"


HOLDUP = own(
    "Batch column with constant hold-up",
    "Balance of the light component over still, trays and drum with the profile of the running reflux, integrated in steps.",
)
STEPS = 400


def _profile(a: float, stages: int, reflux: float, z: float) -> tuple[list[float], list[float]]:
    """Light component from the distillate (first) to the still (last), with the slopes along z = ln[x_D/(1 − x_D)]."""
    share = reflux / (reflux + 1.0)
    heavy = 1.0 / (1.0 + math.exp(z))
    slope = -heavy * (1.0 - heavy)
    top, d_top = heavy, slope
    levels, slopes = [heavy], [slope]
    y, dy = heavy, slope
    for _ in range(stages):
        below = 1.0 + (a - 1.0) * y
        x, dx = a * y / below, dy * a / below**2
        levels.append(x)
        slopes.append(dx)
        y, dy = share * x + (1.0 - share) * top, share * dx + (1.0 - share) * d_top
    return [1.0 - x for x in levels], [-s for s in slopes]


def _run(calc_id: str, v, tray: float, drum: float) -> dict[str, float]:
    a, stages, reflux, charge = v["relative_volatility"], round(v["stages"]), v["reflux_ratio"], v["charge"]
    start = charge - (stages - 1) * tray - drum
    light = charge * v["feed_fraction"]

    def held(levels: list[float]) -> float:
        return tray * sum(levels[1:-1]) + drum * levels[0]

    first = bisect(
        lambda z: (lambda x: start * x[-1] + held(x) - light)(_profile(a, stages, reflux, z)[0]), -30.0, 30.0
    )
    last = bisect(lambda z: _profile(a, stages, reflux, z)[0][-1] - v["end_fraction"], -30.0, 30.0)
    if last >= first:
        raise scope_error(
            calc_id, "the still reaches this end before any distillate is taken.", "Lower x_E or the hold-up."
        )

    def slope(z: float, still: float) -> float:
        x, d = _profile(a, stages, reflux, z)
        return (still * d[-1] + held(d)) / (x[0] - x[-1])

    still, step = start, (last - first) / STEPS
    for k in range(STEPS):
        z = first + k * step
        k1 = slope(z, still)
        k2 = slope(z + 0.5 * step, still + 0.5 * step * k1)
        k3 = slope(z + 0.5 * step, still + 0.5 * step * k2)
        k4 = slope(z + step, still + step * k3)
        still += step / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    if still <= 0.0:
        raise scope_error(calc_id, "the still runs dry before this end.", "Raise x_E or lower the hold-up.")
    begin, end = _profile(a, stages, reflux, first)[0], _profile(a, stages, reflux, last)[0]
    taken = start - still
    gained = light - still * end[-1] - held(end)
    return {
        "taken": taken,
        "purity": gained / taken,
        "recovery": 100.0 * gained / light,
        "top": begin[0],
        "still": begin[-1],
    }


def _formula(v, ctx):
    held = (round(v["stages"]) - 1) * v["tray_holdup"] + v["drum_holdup"]
    if v["end_fraction"] >= v["feed_fraction"]:
        raise value_error(CALC_ID, "the still must end below the charge.", "Check x_E and x_F.")
    if held >= 0.5 * v["charge"]:
        raise scope_error(CALC_ID, "half of the charge or more would hang in the column.", "Check the hold-ups.")
    with_it = _run(CALC_ID, v, v["tray_holdup"], v["drum_holdup"])
    plain = _run(CALC_ID, v, 0.0, 0.0)
    out = {
        "distillate": with_it["taken"],
        "mean_purity": with_it["purity"],
        "recovery": with_it["recovery"],
        "start_purity": with_it["top"],
        "start_still": with_it["still"],
        "held_share": 100.0 * held / v["charge"],
        "plain_distillate": plain["taken"],
        "plain_purity": plain["purity"],
        "plain_recovery": plain["recovery"],
    }
    if v["boilup"] is not None:
        out["time"] = (v["reflux_ratio"] + 1.0) * with_it["taken"] / v["boilup"]
    if out["held_share"] > 10.0:
        ctx.warn(
            "large_holdup", "More than a tenth of the charge hangs in the column: the delay of the stages matters too."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Batch distillation with liquid held in the column: loss of distillate",
        version="1.0.0",
        summary=(
            "Distillate of a batch column at constant reflux when liquid stays on the trays and in the reflux "
            "drum, compared with the same column without this hold-up."
        ),
        keywords=(
            "batch distillation holdup",
            "column holdup batch",
            "tray holdup effect",
            "batch still liquid on trays",
            "间歇精馏 持液量",
            "塔内持液",
            "持液 影响 间歇",
            "回流罐 持液",
            "间歇塔 收率",
        ),
        inputs=(
            VOLATILITY,
            positive("stages", "Ideal stages, with the still as one of them.", "1", "N", whole=True, hard_max=100.0),
            positive("reflux_ratio", "Reflux ratio, held constant.", "1", "R", hard_max=1000.0),
            positive("charge", "Liquid in the still at the start, before the column is filled.", "kmol", "W_0"),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the charge.", "x_F"),
            inner_fraction("end_fraction", "Mole fraction of the light component in the still at the end.", "x_E"),
            Param(
                "tray_holdup", "Liquid held on each ideal stage of the column.", unit="kmol", symbol="H_S", hard_min=0.0
            ),
            Param(
                "drum_holdup",
                "Liquid held in the condenser and the reflux drum.",
                unit="kmol",
                symbol="H_D",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            positive("boilup", "Vapour that rises from the still.", "kmol/h", "V_b", required=False),
        ),
        outputs=(
            Output("distillate", "Distillate taken off.", "kmol", "D"),
            Output("mean_purity", "Mean mole fraction of the light component in it.", "1", "x_M"),
            Output("recovery", "Light component of the charge found in the distillate.", "%", "η_L"),
            Output("start_purity", "Mole fraction in the distillate at the start.", "1", "x_D"),
            Output("start_still", "Mole fraction in the still once the column is filled.", "1", "x_W"),
            Output("held_share", "Liquid held in the column over the charge.", "%", "r_H"),
            Output("plain_distillate", "Distillate without any hold-up, down to the same still.", "kmol", "D_0"),
            Output("plain_purity", "Mean mole fraction in it.", "1", "x_P"),
            Output("plain_recovery", "Light component found in it.", "%", "η_0"),
            Output("time", "Time to take off the distillate.", "h", "t"),
        ),
        formulas=(
            "y_(j+1) = R/(R + 1)·x_j + x_D/(R + 1), y_j = α·x_j/[1 + (α − 1)·x_j]",
            "W·x_W + H_S·Σx_j + H_D·x_D = W_0·x_F at the start, W = W_0 − (N − 1)·H_S − H_D",
            "d(W·x_W + H_S·Σx_j + H_D·x_D) = x_D·dW",
            "D = W_start − W_end, t = (R + 1)·D/V_b",
            "η_L = 100·D·x_M/(W_0·x_F)",
        ),
        assumptions=(
            (
                "The liquid held on each stage and in the drum stays constant. The stages follow the change of the "
                "still without delay."
            ),
            (
                "The column starts with the profile of the chosen reflux. The liquid held at the end drains back and "
                "is not distillate."
            ),
        ),
        limitations=(
            (
                "Large hold-ups also delay the change of the compositions, which smooths the end of a cut. For more "
                "than a tenth of the charge simulate the column in time."
            ),
            "Vapour hold-up is left out.",
        ),
        sources=(
            BATCH,
            HOLDUP,
        ),
        related=(
            "mechanical/X-2201",
            "mechanical/X-2204",
            "mechanical/X-2205",
            "mechanical/X-7305",
        ),
        formula=_formula,
    )
)
