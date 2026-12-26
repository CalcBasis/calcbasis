"""mechanical/Z-9012 — stability of stackers and reclaimers: overturning and drifting."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import YARD_LOADS

CALC_ID = "mechanical/Z-9012"


def _formula(v, ctx):
    hold = v["dead_load"] * v["dead_arm"]
    tip = v["vertical_load"] * v["vertical_arm"] + v["horizontal_load"] * v["horizontal_arm"]
    needed = {"I": 1.5, "II": 1.3, "III": 1.2}[v["load_case"]]
    out = {
        "stabilizing_moment": hold,
        "overturning_moment": tip,
        "needed_overturning_safety": needed,
        "moment_reserve": hold / needed - tip,
    }
    if tip > 0.0:
        out["overturning_safety"] = hold / tip
        if hold / tip < needed * (1.0 - 1e-9):
            ctx.warn("overturning", "The safety against overturning is below the one the standard asks for.")
    if (v["rail_wind"] is None) != (v["braked_share"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the drifting check needs rail_wind and braked_share.", hint="Give both."
        )
    if v["rail_wind"] is not None:
        slope = math.radians(v["rail_slope"])
        free = {"rolling": 0.01, "plain": 0.015}[v["bearings"]]
        braked = v["braked_share"]
        grip = (0.14 * braked + free * (1.0 - braked)) * v["dead_load"] * math.cos(slope) + 0.25 * v["clamp_force"]
        push = v["rail_wind"] + v["dead_load"] * math.sin(slope)
        wanted = {"in_operation": 1.3, "out_of_operation": 1.2}[v["state"]]
        out |= {"drift_force": push, "holding_force": grip, "needed_drift_safety": wanted}
        if push > 0.0:
            out["drift_safety"] = grip / push
            if grip / push < wanted * (1.0 - 1e-9):
                ctx.warn("drifting", "The safety against drifting is too low: add rail clamps or braked wheels.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stability of stackers and reclaimers: overturning and drifting",
        version="1.0.0",
        summary="Safety of a rail mounted stacker, reclaimer or ship loader against overturning about a tipping axis for load cases I to III, and against being pushed along its rails by wind and slope, after ISO 5049-1.",
        keywords=(
            "stacker stability",
            "reclaimer overturning",
            "tipping axis",
            "rail clamp",
            "drifting",
            "抗倾覆",
            "堆取料机稳定",
            "倾覆轴",
            "夹轨器",
            "风载滑行",
            "装船机",
        ),
        inputs=(
            Param(
                "dead_load",
                "Dead load of the machine with its ballast.",
                unit="kN",
                symbol="G_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_arm",
                "Horizontal distance of its centre of gravity from the tipping axis, towards the inside.",
                unit="m",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_load",
                "Sum of the variable vertical forces that act outside the tipping axis.",
                unit="kN",
                symbol="P_V",
                hard_min=0.0,
            ),
            Param(
                "vertical_arm",
                "Their horizontal distance from the tipping axis, towards the outside.",
                unit="m",
                symbol="a",
                hard_min=0.0,
            ),
            Param(
                "horizontal_load",
                "Sum of the variable horizontal forces towards the tipping axis.",
                unit="kN",
                symbol="P_H",
                hard_min=0.0,
            ),
            Param("horizontal_arm", "Their height above the tipping axis.", unit="m", symbol="h", hard_min=0.0),
            Param(
                "load_case",
                "Load case: I main loads, II with additional loads, III with special loads.",
                kind="choice",
                choices=("I", "II", "III"),
            ),
            Param("rail_wind", "Wind force along the rails.", unit="kN", symbol="W", required=False, hard_min=0.0),
            Param(
                "rail_slope",
                "Slope of the rails.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level rails",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "braked_share",
                "Share of the vertical load on wheels that are braked.",
                symbol="k_b",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "clamp_force",
                "Clamping force of all rail clamps together, counted once per jaw that rubs.",
                unit="kN",
                symbol="F_c",
                required=False,
                default=0.0,
                default_reason="no rail clamps",
                hard_min=0.0,
            ),
            Param(
                "bearings",
                "Bearings of the wheels that are not braked.",
                kind="choice",
                choices=("rolling", "plain"),
                required=False,
                default="rolling",
                default_reason="the usual wheels",
            ),
            Param(
                "state",
                "State for the drifting check.",
                kind="choice",
                choices=("in_operation", "out_of_operation"),
                required=False,
                default="in_operation",
                default_reason="working machine",
            ),
        ),
        outputs=(
            Output("stabilizing_moment", "Stabilizing moment.", "kN*m", "M_s"),
            Output("overturning_moment", "Overturning moment.", "kN*m", "M_k"),
            Output("overturning_safety", "Safety against overturning.", "1", "ν_k"),
            Output("needed_overturning_safety", "Safety that the standard asks for.", "1", "ν_n"),
            Output("moment_reserve", "Moment that may be added until this safety is just kept.", "kN*m", "M_r"),
            Output("drift_force", "Force that pushes the machine along.", "kN", "F_d"),
            Output("holding_force", "Force that holds it.", "kN", "F_h"),
            Output("drift_safety", "Safety against drifting.", "1", "ν_d"),
            Output("needed_drift_safety", "Safety that the standard asks for.", "1", "ν_dn"),
        ),
        formulas=(
            "M_s = G_m·f, M_k = P_V·a + P_H·h",
            "ν_k = M_s/M_k ≥ 1.5, 1.3, 1.2",
            "F_h = (0.14·k_b + μ·(1 − k_b))·G_m·cos α + 0.25·F_c, μ = 0.01 or 0.015",
            "ν_d = F_h/(W + G_m·sin α) ≥ 1.3, 1.2",
        ),
        assumptions=(
            "Movable parts of the dead load stand in their worst position, and the tipping axis with the least safety is chosen.",
            "Only variable loads that raise the overturning moment are entered.",
            "Drifting is checked with the dead load alone on the wheels.",
        ),
        limitations=(
            "This is the 1994 edition of ISO 5049-1 as adopted in India. Strength, fatigue and load combinations are not part of this check.",
            "Resting of the wheel on the slope, buffer impact and blocked travel are special loads that you must work out first.",
        ),
        sources=(YARD_LOADS,),
        related=(
            "mechanical/Z-9007",
            "mechanical/K-7002",
            "mechanical/K-7101",
        ),
        formula=_formula,
    )
)
