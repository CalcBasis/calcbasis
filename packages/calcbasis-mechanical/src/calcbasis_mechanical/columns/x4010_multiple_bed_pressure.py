"""mechanical/X-4010 — pressure along a column with several beds."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive

CALC_ID = "mechanical/X-4010"


BEDS = own(
    "Pressure loss of a gas at constant mass flow",
    "p·dp = g·P·dh for a loss in proportion to the specific volume of the gas, integrated over each bed.",
)


def _formula(v, ctx):
    start = p = v["top_pressure"]
    packing = simple = 0.0
    out = {}
    for i, bed in enumerate(v["beds"], 1):
        loss, extra = bed["gradient"] / 1000.0, bed["internals_loss"] / 1000.0
        below = math.sqrt(p * p + 2.0 * loss * bed["reference_pressure"] * bed["height"])
        packing += below - p
        simple += loss * bed["height"] + extra
        p = below + extra
        out[f"pressure_{i}"] = p
    if p > 3.0 * start:
        ctx.warn("wide_range", "The pressure more than trebles: work out the load of each bed again at its pressure.")
    return {
        "bottom_pressure": p,
        "total_loss": p - start,
        "packing_loss": packing,
        "simple_loss": simple,
        "pressure_ratio": p / start,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column with several beds: pressure profile",
        version="1.0.0",
        summary=(
            "Absolute pressure below each bed and at the bottom of a packed column, with the thinner gas at the "
            "top of a vacuum column taken into account."
        ),
        keywords=(
            "packed column pressure profile",
            "several packed beds pressure drop",
            "vacuum column pressure loss beds",
            "absolute pressure bottom packed column",
            "多床层 填料塔 压降",
            "填料塔 压力分布",
            "真空塔 塔釜压力",
            "床层 压降 累加",
        ),
        inputs=(
            positive("top_pressure", "Absolute pressure above the top bed.", "kPa", "P_0"),
            Param(
                "beds",
                "The beds from top to bottom.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    positive("height", "Height of the bed.", "m", "h_i"),
                    positive(
                        "gradient", "Pressure loss per metre at the reference pressure of this bed.", "Pa/m", "g_i"
                    ),
                    positive(
                        "reference_pressure", "Absolute pressure for which the loss per metre holds.", "kPa", "P_i"
                    ),
                    Param(
                        "internals_loss",
                        "Loss of the support, collector and distributor below the bed.",
                        unit="Pa",
                        symbol="j_i",
                        default=0.0,
                        default_reason="left out",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("bottom_pressure", "Absolute pressure below the lowest bed and its internals.", "kPa", "P_n"),
            Output("total_loss", "Pressure loss of the column.", "kPa", "Δp_t"),
            Output("packing_loss", "Part of it in the packing.", "kPa", "Δp_b"),
            Output("simple_loss", "Loss if each loss per metre were taken as constant.", "kPa", "Δp_c"),
            Output("pressure_ratio", "Bottom over top pressure.", "1", "r_P"),
            *(
                Output(f"pressure_{i}", f"Absolute pressure below bed {i} and its internals.", "kPa", f"p_{i}")
                for i in range(1, 11)
            ),
        ),
        formulas=(
            "p_0 = P_0",
            "below bed i: q_i = √(p_(i−1)² + 2·g_i·P_i·h_i)",
            "p_i = q_i + j_i",
            "P_n = p_n, Δp_t = P_n − P_0, r_P = P_n/P_0",
            "Δp_b = Σ (q_i − p_(i−1))",
            "Δp_c = Σ (g_i·h_i + j_i)",
        ),
        assumptions=(
            (
                "The mass flow and the temperature are the same over the height of one bed, so the loss is in "
                "proportion to 1/p."
            ),
            "The weight of the gas is left out.",
        ),
        limitations=(
            "Close to flooding the loss rises faster than 1/p: keep the beds below about 80 % of flooding.",
            (
                "Take the loss per metre from mechanical/S-4102, mechanical/S-4103 or mechanical/X-4003 at the load "
                "of each bed."
            ),
        ),
        sources=(BEDS,),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/X-2309",
            "mechanical/X-3110",
            "mechanical/X-4003",
        ),
        formula=_formula,
    )
)
