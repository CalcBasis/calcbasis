"""mechanical/J-8405 — fatigue of timber bridge members and joints (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_BRIDGE_SCOPE, en1995_bridge, missing, wrong

CALC_ID = "mechanical/J-8405"


_DETAIL = {  # limit of the ratio, a and b of Table A.1
    "compression": (0.6, 2.0, 9.0),
    "bending_tension": (0.2, 9.5, 1.1),
    "shear": (0.15, 6.7, 1.3),
    "dowels": (0.4, 6.0, 2.0),
    "nails": (0.1, 6.9, 1.2),
    "other_joint": (0.15, None, None),
}


def _formula(v, ctx):
    high, low = v["stress_max"], v["stress_min"]
    if abs(low) > high:
        raise wrong(
            CALC_ID, "stress_min is numerically larger than stress_max.", "Exchange them, with the signs turned."
        )
    limit, a, b = _DETAIL[v["detail"]]
    design = v["strength"] / v["safety_factor"]
    ratio = (high - low) / design
    needed = ratio > limit * (1.0 + 1e-9)
    if v["daily_vehicles"] < 1000.0:
        ctx.warn("little_traffic", "The standard counts at least 1000 vehicles in a day, and so does this result.")
    cycles = 365.0 * max(v["daily_vehicles"], 1000.0) * v["heavy_share"]
    out = {"stress_ratio": ratio, "ratio_limit": limit, "check_needed": float(needed), "cycles_per_year": cycles}
    if a is None:
        out["utilization"] = ratio / limit
        if needed:
            ctx.warn("ratio_exceeded", "This joint has no fatigue curve. Keep the ratio below its limit or test it.")
        return out
    if v["life"] * cycles < 1.0:
        raise missing(CALC_ID, "there is less than one load cycle.", "Check heavy_share and life.")
    swing = low / high
    beta = 3.0 if v["consequences"] == "substantial" else 1.0
    factor = max(1.0 - (1.0 - swing) / (a * (b - swing)) * math.log10(beta * cycles * v["life"]), 0.0)
    out["fatigue_factor"] = factor
    out["fatigue_strength"] = factor * design
    if factor > 0.0:
        out["utilization"] = high / out["fatigue_strength"]
    if needed and high > out["fatigue_strength"] * (1.0 + 1e-9):
        ctx.warn("overloaded", "The detail does not last for the design life. Lower the stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of timber bridge members and joints (Eurocode 5)",
        version="1.0.0",
        summary="Fatigue check of timber members, dowels and nails under traffic: whether a check is needed, the cycles in the life of the bridge and the reduced strength.",
        keywords=(
            "timber fatigue",
            "load cycles",
            "lorry traffic",
            "疲劳",
            "疲劳强度",
            "循环次数",
            "货车",
            "EN 1995-2",
            "timber bridge",
            "木桥",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "detail",
                "Kind of stress or joint. compression: along or across the grain.",
                kind="choice",
                choices=("compression", "bending_tension", "shear", "dowels", "nails", "other_joint"),
            ),
            Param(
                "stress_max",
                "Numerically largest design stress or force from the fatigue load.",
                unit="MPa",
                symbol="σ_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_min",
                "Numerically smallest one. Negative if the sign changes.",
                unit="MPa",
                symbol="σ_min",
                required=False,
                default=0.0,
                default_reason="the load leaves the bridge",
            ),
            Param(
                "strength",
                "Characteristic strength for static loads. For joints enter forces per area in the same way.",
                unit="MPa",
                symbol="f_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety_factor",
                "Partial factor for fatigue.",
                symbol="γ_M,fat",
                required=False,
                default=1.0,
                default_reason="recommended value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "daily_vehicles",
                "Mean number of vehicles in a day, 1000 at least.",
                symbol="n_ADT",
                required=False,
                default=1000.0,
                default_reason="the least number",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heavy_share",
                "Share of heavy lorries.",
                symbol="α",
                required=False,
                default=0.1,
                default_reason="the example of the standard",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "life",
                "Design life of the bridge.",
                unit="year",
                symbol="t_L",
                required=False,
                default=100.0,
                default_reason="usual for bridges",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "consequences",
                "Would a failure have substantial consequences?",
                kind="choice",
                choices=("substantial", "minor"),
                required=False,
                default="substantial",
                default_reason="the safe side",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("stress_ratio", "Range of stress over the design strength.", "1", "κ"),
            Output("ratio_limit", "Limit below which no check is needed.", "1", "κ_lim"),
            Output("check_needed", "1: a check is needed. 0: it is not.", "1", "m_f"),
            Output("cycles_per_year", "Stress cycles in a year.", "1", "N_obs"),
            Output("fatigue_factor", "Reduction of the strength.", "1", "k_fat"),
            Output("fatigue_strength", "Design fatigue strength.", "MPa", "f_fat,d"),
        ),
        formulas=(
            "κ = |σ_max - σ_min|/(f_k/γ_M,fat)",
            "N_obs = 365·n_ADT·α",
            "k_fat = 1 - (1 - R)/(a·(b - R))·log10(β·N_obs·t_L) ≥ 0, R = σ_min/σ_max",
            "σ_max ≤ f_fat,d = k_fat·f_k/γ_M,fat",
        ),
        assumptions=(
            "The full spectrum of loads is replaced by equal cycles between both stresses.",
            "The logarithm has the base 10.",
        ),
        limitations=(
            EC5_BRIDGE_SCOPE,
            "The values for dowels come from tests with tight dowels of 12 mm. Thicker dowels and loose bolts may do worse.",
            "If the ratio keeps its limit the check is not needed, whatever the utilization says.",
            "Take the stresses from an elastic analysis with the fatigue load model of EN 1991-2, with the slip of the joints.",
            "Steel parts and concrete have their own fatigue checks.",
        ),
        sources=(en1995_bridge("Annex A", "Equations A.1 to A.6, Table A.1 and the limits of the ratio."),),
        related=(
            "mechanical/J-8403",
            "mechanical/J-8404",
            "mechanical/J-7201",
            "mechanical/J-7214",
        ),
        formula=_formula,
    )
)
