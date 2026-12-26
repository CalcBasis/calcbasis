"""mechanical/X-7301 — stages and HETP from a test at total reflux."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-7301"


FENSKE = own(
    "Stages at total reflux with constant relative volatility",
    "At total reflux the vapour that rises has the composition of the liquid that falls, so each stage multiplies the "
    "ratio of the two components by the relative volatility (Fenske).",
)


def _formula(v, ctx):
    top, bottom = v["top_fraction"], v["bottom_fraction"]
    if bottom >= top:
        raise value_error(CALC_ID, "the light component must be richer at the top.", "Check the two samples.")
    low = v["bottom_volatility"] if v["bottom_volatility"] is not None else v["top_volatility"]
    mean = math.sqrt(v["top_volatility"] * low)
    stages = math.log(top / (1.0 - top) * (1.0 - bottom) / bottom) / math.log(mean)
    column = stages - 1.0 if v["reboiler_stage"] == "yes" else stages
    out = {
        "stages": stages,
        "column_stages": max(column, 0.0),
        "mean_volatility": mean,
        "volatility_error": math.log(mean) / math.log(1.01 * mean) - 1.0,
    }
    if column <= 0.0:
        raise scope_error(
            CALC_ID, "the still alone gives this separation.", "Check the samples, or whether the reboiler counts."
        )
    if v["packed_height"] is not None:
        out["plate_height"] = v["packed_height"] / column
        out["stages_per_metre"] = column / v["packed_height"]
    if v["trays"] is not None:
        out["tray_efficiency"] = column / v["trays"]
    if max(top, 1.0 - bottom) > 0.995:
        ctx.warn("very_pure", "One end is purer than 99.5 %: a small error of the analysis changes the result a lot.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column test at total reflux: stages, HETP and tray efficiency",
        version="1.0.0",
        summary=(
            "Ideal stages that a column shows in a test at total reflux with two components, and from them the "
            "height equivalent to a theoretical plate of its packing or the mean efficiency of its trays."
        ),
        keywords=(
            "total reflux test",
            "measure HETP",
            "Fenske equation column test",
            "tray efficiency test",
            "packing performance test",
            "number of theoretical plates of a column",
            "全回流试验",
            "全回流测理论板数",
            "等板高度测定",
            "芬斯克方程",
            "填料性能试验",
            "全塔效率测定",
        ),
        inputs=(
            inner_fraction("top_fraction", "Mole fraction of the light component at the top.", "x_D"),
            inner_fraction("bottom_fraction", "Mole fraction of the light component at the bottom.", "x_B"),
            Param(
                "top_volatility",
                "Relative volatility at the top.",
                symbol="α_D",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "bottom_volatility",
                "Relative volatility at the bottom; without it that at the top.",
                symbol="α_B",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "reboiler_stage",
                "yes: the bottom sample is the liquid of the reboiler, which counts as one stage; no: it is taken from the column.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="sample from the still",
            ),
            positive("packed_height", "Height of the packing.", "m", "Z", required=False),
            positive("trays", "Number of trays.", "1", "N_t", required=False, whole=True),
        ),
        outputs=(
            Output("stages", "Ideal stages between the two samples.", "1", "N"),
            Output("column_stages", "Ideal stages of the column itself.", "1", "N_c"),
            Output("mean_volatility", "Geometric mean of the relative volatility.", "1", "α_m"),
            Output("plate_height", "Height equivalent to a theoretical plate (HETP).", "m", "H_e"),
            Output("stages_per_metre", "Ideal stages per metre of packing.", "1/m", "n_m"),
            Output("tray_efficiency", "Mean efficiency of the trays.", "1", "E_o"),
            Output("volatility_error", "Relative change of the stages if α_m is 1 % larger.", "1", "e_α"),
        ),
        formulas=(
            "α_m = (α_D·α_B)^(1/2)",
            "N = ln{x_D·(1 − x_B)/[x_B·(1 − x_D)]}/ln α_m",
            "N_c = N − 1 with the reboiler as a stage, else N_c = N",
            "H_e = Z/N_c, n_m = N_c/Z",
            "E_o = N_c/N_t",
            "e_α = ln α_m/ln(1.01·α_m) − 1",
        ),
        assumptions=(
            "Total reflux in a steady state: no feed and no product, or so little that it does not matter.",
            "Two components; the condenser is total and adds no stage.",
        ),
        limitations=(
            ("Test mixtures with a volatility near 1 need a precise value of it: the last output shows what 1 % does."),
            (
                "At purities above 99 % the analysis decides; choose a mixture and height that keep both ends between "
                "about 1 and 99 %."
            ),
            "The efficiency at total reflux is close to that in operation only at a similar vapour load.",
        ),
        sources=(FENSKE,),
        related=(
            "mechanical/S-4011",
            "mechanical/S-4105",
            "mechanical/S-4010",
            "mechanical/X-2101",
        ),
        formula=_formula,
    )
)
