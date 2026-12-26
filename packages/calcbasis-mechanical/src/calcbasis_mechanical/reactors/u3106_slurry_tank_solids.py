"""mechanical/U-3106 — solids in a continuous slurry tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, own, positive

CALC_ID = "mechanical/U-3106"


def _formula(v, ctx):
    ratio, k = v["withdrawal_ratio"], v["rate_constant"]
    liquid = v["volume"] / v["flow"]
    solids = liquid / ratio
    inside = v["feed_solids"] / (ratio + k * liquid)
    if inside > 5.0 * max(v["feed_solids"], v["start_solids"]):
        ctx.warn(
            "piles_up", "The tank would hold more than five times the solids of the feed: check that it can stir them."
        )
    return {
        "tank_solids": inside,
        "outlet_solids": ratio * inside,
        "holdup": inside * v["volume"],
        "residence_liquid": liquid,
        "residence_solids": solids,
        "conversion": k * solids / (1.0 + k * solids),
        "settling_time": math.log(20.0) / (ratio / liquid + k),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Continuous slurry tank: solids that stay longer than the liquid",
        version="1.0.0",
        summary=(
            "Solids held in a stirred tank whose outlet carries less or more solids than the mean of the tank, "
            "their residence time, and the conversion of solids that react or dissolve at a first order rate."
        ),
        keywords=(
            "slurry CSTR solids holdup",
            "solids residence time",
            "withdrawal ratio",
            "isokinetic withdrawal",
            "catalyst slurry tank",
            "浆液釜",
            "固体停留时间",
            "固体滞留量",
            "出料不均匀",
            "悬浮液出料比",
        ),
        inputs=(
            positive("volume", "Volume of the slurry in the tank.", "m**3", "V"),
            positive("flow", "Flow of the slurry.", "m**3/h", "q"),
            positive("feed_solids", "Solids in the feed per volume of slurry.", "kg/m**3", "C_f"),
            Param(
                "withdrawal_ratio",
                "Solids per volume in the outlet over the mean in the tank; from samples.",
                unit="1",
                symbol="f_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
                required=False,
                default=1.0,
                default_reason="well mixed",
            ),
            nonnegative(
                "rate_constant",
                "First order rate constant of the solids, for dissolving or reacting solids.",
                "1/h",
                "k_s",
                required=False,
                default=0.0,
                default_reason="solids do not react",
            ),
            nonnegative(
                "start_solids",
                "Solids in the tank at the start, for the time until it is steady.",
                "kg/m**3",
                "C_i",
                required=False,
                default=0.0,
                default_reason="clear liquid",
            ),
        ),
        outputs=(
            Output("tank_solids", "Mean solids per volume in the tank.", "kg/m**3", "C_t"),
            Output("outlet_solids", "Solids per volume in the outlet.", "kg/m**3", "C_o"),
            Output("holdup", "Mass of solids in the tank.", "kg", "m_s"),
            Output("residence_liquid", "Residence time of the liquid.", "h", "τ_L"),
            Output("residence_solids", "Mean residence time of the solids.", "h", "τ_s"),
            Output("conversion", "Share of the solids that reacts.", "1", "X_s"),
            Output("settling_time", "Time until 95 % of the change to the steady state is done.", "h", "t_95"),
        ),
        formulas=(
            "q·C_f = q·f_w·C_t + k_s·C_t·V",
            "C_o = f_w·C_t, m_s = C_t·V, τ_L = V/q, τ_s = τ_L/f_w",
            "X_s = k_s·τ_s/(1 + k_s·τ_s), t_95 = ln(20)/(f_w/τ_L + k_s)",
        ),
        assumptions=(
            ("The solids are spread in the same way at all times, so the ratio of the outlet to the tank is constant."),
            "Constant slurry flow; the volume of the solids that react is neglected.",
        ),
        limitations=(
            "With particles of different size the coarse ones stay longest: use one calculation per size.",
            (
                "Below the speed that lifts all solids from the bottom there is no steady state: check the suspension "
                "first."
            ),
        ),
        sources=(
            own(
                "Balance of the solids in the tank",
                "Solids in, out and reacting in the steady state and during the start; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/S-5006",
            "mechanical/U-3101",
            "mechanical/U-3105",
            "mechanical/U-7201",
        ),
        formula=_formula,
    )
)
