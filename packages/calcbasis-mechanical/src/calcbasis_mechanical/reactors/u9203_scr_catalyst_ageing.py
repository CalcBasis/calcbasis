"""mechanical/U-9203 — ageing of the catalyst of an SCR reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import exp_or_zero, nonnegative, own, positive
from ._treatment import SCR_MANUAL

CALC_ID = "mechanical/U-9203"


def _formula(v, ctx):
    tau, low, n = v["time_constant"], v["lowest_share"], v["layers"]
    share = exp_or_zero(-v["operating_hours"] / tau)
    total = -tau * math.log(low)
    after = share + 1.0 / n if v["measure"] == "add" else ((n - 1.0) * share + 1.0) / n
    out = {
        "activity": v["fresh_activity"] * share,
        "activity_share": share,
        "time_left": max(0.0, total - v["operating_hours"]),
        "time_total": total,
        "share_after": after,
        "time_after": max(0.0, tau * math.log(after / low)),
    }
    if share < low:
        ctx.warn("too_old", "The activity is already below the lowest one allowed.")
    if after < low:
        ctx.warn("not_enough", "Even with this measure the activity stays too low: change more layers.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="SCR catalyst ageing and time to add or change a layer",
        version="1.0.0",
        summary=(
            "Activity of the catalyst of a reactor for the removal of nitrogen oxides after its operating hours, "
            "the time until a lowest activity, and the activity of the reactor after a layer is added or changed."
        ),
        keywords=(
            "SCR catalyst deactivation",
            "catalyst management plan",
            "catalyst activity decay",
            "catalyst replacement",
            "reactor potential",
            "SCR催化剂失活",
            "脱硝催化剂寿命",
            "催化剂更换",
            "备用层",
            "脱硝活性",
        ),
        inputs=(
            positive("fresh_activity", "Activity of the fresh catalyst.", "m/h", "K_o"),
            positive("time_constant", "Time constant of the decay.", "h", "τ_d"),
            nonnegative("operating_hours", "Operating hours of the catalyst now.", "h", "θ_h"),
            Param(
                "lowest_share",
                "Lowest mean activity that still meets the limit, over that of the fresh catalyst.",
                unit="1",
                symbol="f_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.7,
                default_reason="choice of this calculation; take it from the design",
            ),
            Param(
                "layers",
                "Layers of catalyst now.",
                unit="1",
                symbol="n_l",
                hard_min=1.0,
                hard_max=10.0,
                whole=True,
                required=False,
                default=3.0,
                default_reason="usual number",
            ),
            Param(
                "measure",
                "add: a fresh layer more. change: one layer is replaced by a fresh one.",
                kind="choice",
                choices=("add", "change"),
                default="add",
                default_reason="first step if there is an empty layer",
            ),
        ),
        outputs=(
            Output("activity", "Activity now.", "m/h", "K"),
            Output("activity_share", "Activity over that of the fresh catalyst.", "1", "f_K"),
            Output("time_left", "Operating hours from now until the lowest activity.", "h", "θ_l"),
            Output("time_total", "Operating hours of a fresh catalyst until the lowest activity.", "h", "θ_t"),
            Output(
                "share_after",
                "Sum of the activity of all layers after the measure, over the layers of now with fresh catalyst.",
                "1",
                "f_a",
            ),
            Output(
                "time_after", "Operating hours from the measure until the lowest activity is reached again.", "h", "θ_a"
            ),
        ),
        formulas=(
            "K = K_o·exp(−θ_h/τ_d), f_K = K/K_o",
            "θ_t = −τ_d·ln f_l, θ_l = max(0, θ_t − θ_h)",
            "add: f_a = f_K + 1/n_l; change: f_a = [(n_l − 1)·f_K + 1]/n_l; θ_a = τ_d·ln(f_a/f_l)",
        ),
        assumptions=(
            "All layers have the same surface and age, and the fresh one ages at the same rate.",
            "The removal depends on the sum of the activity times the surface of the layers.",
        ),
        limitations=(
            (
                "Arsenic, alkali and phosphorus from the fuel can wear the first layer much faster: use measured "
                "activities."
            ),
            "Plugging and erosion take surface away without a lower activity in the test.",
            "Each added layer raises the pressure loss and the oxidation of SO2.",
        ),
        sources=(
            SCR_MANUAL,
            own("Layers of different age", "Activities of the layers added up, as each has the same surface."),
        ),
        related=(
            "mechanical/U-9201",
            "mechanical/U-9202",
            "mechanical/U-2202",
            "mechanical/U-2204",
        ),
        formula=_formula,
    )
)
