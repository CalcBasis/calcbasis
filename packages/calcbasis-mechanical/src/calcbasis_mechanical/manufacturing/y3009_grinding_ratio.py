"""mechanical/Y-3009 — grinding ratio and use of the wheel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WHEEL_USE, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-3009"


def _formula(v, ctx):
    if v["worn_diameter"] >= v["wheel_diameter"]:
        raise scope_error(CALC_ID, "the worn wheel is not smaller than the new one.", "Check both diameters.")
    if v["grinding_ratio"] is None:
        need(CALC_ID, v, ("trial_parts", "trial_wear"), "without the grinding ratio")
        worn = math.pi * v["wheel_diameter"] * v["wheel_width"] * v["trial_wear"] / 1000.0
        ratio = v["trial_parts"] * v["part_volume"] / worn
    else:
        reject_unused(CALC_ID, v, ("trial_parts", "trial_wear"), "the grinding ratio is given")
        ratio = v["grinding_ratio"]
    mean = (v["wheel_diameter"] + v["worn_diameter"]) / 2.0
    each = 1000.0 * v["part_volume"] / (ratio * math.pi * mean * v["wheel_width"])
    parts = v["wear_limit"] / each * (1.0 + 1e-9)
    if parts < 1.0:
        raise scope_error(
            CALC_ID, "one part wears the wheel beyond the limit.", "Allow more wear or dress during the part."
        )
    parts = math.floor(parts) if parts < 1e15 else parts
    usable = 500.0 * (v["wheel_diameter"] - v["worn_diameter"])
    step = parts * each + v["dressing_depth"]
    dressings = usable / step * (1.0 + 1e-9)
    if dressings < 1.0:
        raise scope_error(CALC_ID, "the wheel is used up before its first dressing.", "Check the wear limit.")
    dressings = math.floor(dressings) if dressings < 1e15 else dressings
    out = {
        "ratio": ratio,
        "wear_per_part": each,
        "parts_per_dressing": parts,
        "dressings": dressings,
        "parts_per_wheel": dressings * parts,
        "dressing_share": 100.0 * v["dressing_depth"] / step,
    }
    if v["wheel_price"] is not None:
        out["cost_per_part"] = v["wheel_price"] / (dressings * parts)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grinding ratio and use of the wheel",
        version="1.0.0",
        summary="Grinding ratio from a trial or the wear of the wheel from the ratio, with the parts per dressing, the parts per wheel with the dressing losses, and the wheel cost per part.",
        keywords=(
            "grinding ratio",
            "G-ratio",
            "wheel wear",
            "wheel cost",
            "dressing",
            "磨削比",
            "砂轮消耗",
            "砂轮磨损",
            "修整",
        ),
        inputs=(
            Param(
                "part_volume",
                "Volume ground off per part.",
                unit="mm**3",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_diameter",
                "Diameter of the wheel, new.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "worn_diameter",
                "Diameter at which it is replaced.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wheel_width", "Width that wears.", unit="mm", symbol="b_s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "grinding_ratio",
                "Volume ground over wheel volume worn.",
                symbol="G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_parts",
                "Parts of a trial, to get the ratio.",
                symbol="N_v",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "trial_wear",
                "Loss of radius in the trial.",
                unit="um",
                symbol="Δr_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wear_limit",
                "Loss of radius at which the wheel is dressed.",
                unit="um",
                symbol="Δr_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("dressing_depth", "Radius taken off by one dressing.", unit="um", symbol="a_d", hard_min=0.0),
            Param("wheel_price", "Price of a wheel.", symbol="K_s", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("ratio", "Grinding ratio.", "1", "G_r"),
            Output("wear_per_part", "Loss of radius per part.", "um", "Δr_1"),
            Output("parts_per_dressing", "Whole parts between dressings.", "1", "N_d"),
            Output("dressings", "Dressings per wheel.", "1", "i_d"),
            Output("parts_per_wheel", "Parts per wheel.", "1", "N_s"),
            Output("dressing_share", "Share of the wheel lost by dressing.", "percent", "q_d"),
            Output("cost_per_part", "Wheel cost per part.", "1", "K_1"),
        ),
        formulas=(
            "G = N_v·V_w/(π·d_s·b_s·Δr_v)",
            "Δr_1 = V_w/(G·π·d_m·b_s), d_m = (d_s + d_e)/2",
            "N_d = ⌊Δr_a/Δr_1⌋",
            "i_d = ⌊(d_s − d_e)/2/(N_d·Δr_1 + a_d)⌋",
            "N_s = i_d·N_d",
        ),
        assumptions=(
            "The wheel wears evenly over its width; the mean diameter stands for its whole life.",
            "The spindle speed is raised as the wheel gets smaller, so the ratio stays the same.",
        ),
        limitations=(
            "Wear of the edges and of a profile often calls for dressing earlier than the mean wear.",
            "A higher ratio is not always better: a hard wheel may burn the part.",
        ),
        sources=(WHEEL_USE,),
        related=(
            "mechanical/Y-3001",
            "mechanical/Y-3002",
            "mechanical/Y-3013",
        ),
        formula=_formula,
    )
)
