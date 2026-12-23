"""mechanical/T-3107 — weight of the foundation against the uplift of the anchors (API 650, 5.12.13)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, WATER, api650, optional_zero, positive
from ._foundation import CONCRETE, SOIL

CALC_ID = "mechanical/T-3107"


def _formula(v, ctx):
    wall, height = v["wall_width"] / 1000.0, v["wall_height"]
    foot, thick, cover = v["footing_width"] / 1000.0, v["footing_height"], v["soil_cover"]
    if thick > 0.0 and foot < wall:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the footing is narrower than the wall.",
            hint="footing_width is the full width of the footing below the wall.",
        )
    if thick == 0.0 and (foot > 0.0 or cover > 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a footing needs its height.",
            hint="Give footing_height, or leave footing_width and soil_cover out.",
        )
    if cover > height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the soil stands higher than the wall.",
            hint="soil_cover is the depth of soil on top of the footing.",
        )
    # Ground water takes its own density off everything that lies below it.
    lift = WATER if v["ground_water"] == "yes" else 0.0
    around = math.pi * v["diameter"]
    force = GRAVITY / 1000.0
    concrete = (wall * height + foot * thick) * (v["concrete_density"] - lift) * force * around
    soil = max(foot - wall, 0.0) * cover * (v["soil_density"] - lift) * force * around
    weight = concrete + soil
    need = v["safety_factor"] * v["net_uplift"]
    if weight < need * (1.0 - 1e-9):
        ctx.warn("foundation_too_light", "The foundation is lighter than the uplift. Make it heavier or use piles.")
    result = {
        "utilization": 100.0 * need / weight,
        "foundation_weight": weight,
        "concrete_weight": concrete,
        "soil_weight": soil,
        "needed_weight": need,
        "missing_weight": max(need - weight, 0.0),
        "uplift_per_length": v["net_uplift"] / around,
    }
    if v["anchor_area"] is not None:
        if v["anchor_yield"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pull-out strength needs the yield strength of the anchor.",
                hint="Give anchor_yield together with anchor_area.",
            )
        result["pullout_strength"] = v["anchor_area"] * v["anchor_yield"] / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 foundation weight against tank uplift",
        version="1.0.0",
        summary="Compares the weight of the ringwall, its footing and the soil on it with the net uplift of an anchored storage tank, and gives the pull-out strength that each anchor needs in the concrete, by API 650, 5.12.",
        keywords=(
            "counterbalancing weight tank foundation",
            "ringwall weight against uplift",
            "anchored tank foundation uplift",
            "anchor embedment strength tank",
            "储罐基础抗拔",
            "环墙自重抗上拔",
            "锚栓锚固强度",
        ),
        inputs=(
            DIAMETER,
            positive("net_uplift", "Net uplift of the load case, from mechanical/T-5103.", "kN", "U"),
            positive("wall_width", "Width of the ringwall.", "mm", "b"),
            positive("wall_height", "Height of the ringwall above the footing.", "m", "h_w", hard_max=10.0),
            optional_zero("footing_width", "Full width of the footing.", "mm", "b_f", "no footing"),
            optional_zero("footing_height", "Height of the footing.", "m", "h_f", "no footing", hard_max=5.0),
            optional_zero("soil_cover", "Depth of soil on top of the footing.", "m", "h_s", "no soil counted"),
            Param(
                "ground_water",
                "Can ground water rise to the top of the foundation?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="foundation above the ground water",
            ),
            Param(
                "safety_factor",
                "Factor on the uplift.",
                symbol="S",
                default=1.0,
                default_reason="the load cases of API 650, Table 5-21 hold their own margins",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive("anchor_area", "Root area of one anchor.", "mm**2", "A_b", required=False),
            positive("anchor_yield", "Yield strength of the anchor.", "MPa", "F_y", required=False),
            CONCRETE,
            SOIL,
        ),
        outputs=(
            Output("utilization", "Needed over existing weight.", "percent", "η"),
            Output("foundation_weight", "Weight that holds the tank down.", "kN", "W_f"),
            Output("concrete_weight", "Weight of wall and footing.", "kN", "W_c"),
            Output("soil_weight", "Weight of the soil on the footing.", "kN", "W_s"),
            Output("needed_weight", "Uplift with its factor.", "kN", "W_req"),
            Output("missing_weight", "Weight still to add.", "kN", "ΔW"),
            Output("uplift_per_length", "Uplift on one metre of wall.", "kN/m", "u"),
            Output("pullout_strength", "Strength of one anchor in the concrete.", "kN", "P_p"),
        ),
        formulas=(
            "W_c = π·D·(b·h_w + b_f·h_f)·(ρ_c − ρ_w)·g",
            "W_s = π·D·(b_f − b)·h_s·(ρ_s − ρ_w)·g, ρ_w = 1000 kg/m³ with ground water, otherwise 0",
            "W_f = W_c + W_s, W_req = S·U, η = W_req/W_f, ΔW = W_req − W_f, not below 0",
            "u = U/(π·D), P_p = A_b·F_y",
        ),
        assumptions=(
            "The wall is stiff and well reinforced, so that its whole weight acts against the uplift.",
            "The soil stands on both sides of the wall to the same depth. Friction in the soil is not counted.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The formulas of API 650 turn a wind or seismic moment into an even uplift around the tank. The overturning of the foundation and the ground pressure are separate checks, see mechanical/T-3102.",
            "The soil density with ground water is the saturated one.",
            "The strength of the concrete around the anchor needs the concrete code.",
        ),
        sources=(
            api650(
                "5.12.12 and 5.12.13",
                "Counterbalancing weight, soil above the footing, and embedment for the yield strength of the anchor.",
            ),
        ),
        related=("mechanical/T-5103", "mechanical/T-3101", "mechanical/T-3102", "mechanical/T-6008"),
        formula=_formula,
    )
)
