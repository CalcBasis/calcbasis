"""mechanical/R-8301 — Loads for taking a precast member out of its mould, lifting and placing it (JGJ 1, GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    statics,
)
from ._prestress import gb50666

CALC_ID = "mechanical/R-8301"
SAFETY = {"lifting": 4.0, "multi_use": 5.0}
jgj1 = _read(
    "JGJ 1-2014, Technical specification for precast concrete structures", _MOHURD, 2014, _LIBRARY + "4c083b24.html"
)


def _formula(v, ctx):
    weight, area = v["weight"], v["mould_area"]
    moulded = v["mould_factor"] * weight + v["suction"] * area
    release = max(moulded, 1.5 * weight)
    lifting = v["lifting_factor"] * weight
    placing = v["placing_factor"] * weight
    angle = v["sling_angle"]
    if angle < 45.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slings must rise at 45° or more from the horizontal.",
            hint="Use longer slings or a spreader beam.",
        )
    if angle < 60.0 * (1.0 - 1e-9):
        ctx.warn("flat_sling", "The slings should rise at 60° or more. Use longer slings or a spreader beam.")
    worst = max(release, lifting, placing)
    counted = v["points"]
    lift = worst / counted
    pull = lift / math.sin(math.radians(angle))
    result = {
        "release_load": release,
        "lifting_load": lifting,
        "placing_load": placing,
        "worst_load": worst,
        "worst_factor": worst / weight,
        "point_force": lift,
        "sling_force": pull,
        "side_force": lift / math.tan(math.radians(angle)) if angle < 90.0 else 0.0,
        "needed_insert": SAFETY[v["insert"]] * pull,
    }
    if v["insert_strength"] is not None:
        use = 100.0 * SAFETY[v["insert"]] * pull / v["insert_strength"]
        result["insert_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("insert_too_weak", "The lifting insert is too weak. Use a stronger one or more lifting points.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Loads for taking a precast member out of its mould, lifting and placing it (JGJ 1, GB 50666)",
        version="1.0.0",
        summary="Equivalent weight of a precast member when it leaves the mould, is lifted, moved, turned and put in place, the force on each lifting point and sling, and the check of the lifting inserts, to JGJ 1 and GB 50666.",
        keywords=(
            "precast",
            "demoulding",
            "suction",
            "lifting",
            "dynamic factor",
            "sling force",
            "lifting insert",
            "JGJ 1",
            "GB 50666",
            "脱模吸附力",
            "吊装",
            "动力系数",
            "预埋吊件",
            "预制构件",
        ),
        inputs=(
            positive("weight", "Weight of the member, characteristic value.", "kN", "G"),
            not_negative(
                "mould_area", "Area of the member that touches the mould and is pulled off it.", "m**2", "A_m"
            ),
            Param(
                "points",
                "Number of lifting points that carry the load. With four slings from one hook count three, or two if the member is stiff.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
            ),
            Param(
                "sling_angle",
                "Angle between the slings and the horizontal.",
                unit="deg",
                symbol="β",
                default=90.0,
                default_reason="vertical slings or a spreader beam",
                hard_min=1.0,
                hard_max=90.0,
            ),
            Param(
                "mould_factor",
                "Dynamic factor when the member leaves the mould. At least 1.2.",
                unit="1",
                symbol="k_1",
                default=1.2,
                default_reason="JGJ 1, 6.2.3",
                hard_min=1.2,
            ),
            Param(
                "suction",
                "Suction between member and mould. At least 1.5 kPa.",
                unit="kPa",
                symbol="q_s",
                default=1.5,
                default_reason="JGJ 1, 6.2.3",
                hard_min=1.5,
            ),
            Param(
                "lifting_factor",
                "Dynamic factor for lifting and transport.",
                unit="1",
                symbol="k_2",
                default=1.5,
                default_reason="JGJ 1, 6.2.2",
                hard_min=1.0,
            ),
            Param(
                "placing_factor",
                "Dynamic factor for turning and placing.",
                unit="1",
                symbol="k_3",
                default=1.2,
                default_reason="JGJ 1, 6.2.2",
                hard_min=1.0,
            ),
            Param(
                "insert",
                "Kind of insert: lifting for a plain lifting insert, multi_use for one that is used for several jobs.",
                kind="choice",
                choices=("lifting", "multi_use"),
                default="lifting",
                default_reason="a plain lifting insert",
            ),
            positive(
                "insert_strength",
                "Strength of one insert in the direction of the sling, from the characteristic strength of its material or from tests.",
                "kN",
                "R_c",
                False,
            ),
        ),
        outputs=(
            Output("worst_load", "Largest equivalent weight.", "kN", "G_m"),
            Output("release_load", "Equivalent weight when the member leaves the mould.", "kN", "G_1"),
            Output("lifting_load", "Equivalent weight for lifting and transport.", "kN", "G_2"),
            Output("placing_load", "Equivalent weight for turning and placing.", "kN", "G_3"),
            Output("worst_factor", "Largest equivalent weight over the weight.", "1", "k_m"),
            Output("point_force", "Upward force on each lifting point.", "kN", "F_v"),
            Output("sling_force", "Force in each sling.", "kN", "F_s"),
            Output("side_force", "Sideways part of it, which presses the member together.", "kN", "F_h"),
            Output("needed_insert", "Strength that one insert needs.", "kN", "R_n"),
            Output("insert_utilization", "Check of the insert.", "percent", "η"),
        ),
        formulas=(
            "G_1 = max(k_1·G + q_s·A_m, 1.5·G)",
            "G_2 = k_2·G, G_3 = k_3·G, G_m = max(G_1, G_2, G_3), k_m = G_m/G",
            "F_v = G_m/n, F_s = F_v/sin β, F_h = F_v/tan β",
            "R_n = K_c·F_s ≤ R_c, K_c = 4 for a plain lifting insert, 5 for one used for several jobs",
        ),
        assumptions=("All points that count carry the same force.",),
        limitations=(
            "Follows JGJ 1-2014 and GB 50666-2011. No newer editions were found in December 2026; check before use.",
            "Ribs, deep moulds and rough faces can stick with much more than 1.5 kPa. Tests then give the suction.",
            "Lifting loops of HPB300 bars follow GB/T 50010 (mechanical/C-4509).",
            "The concrete around the insert must hold too, with the strength it has at that time.",
            "Wind on large panels is not part of this.",
        ),
        sources=(
            jgj1("6.2.2, 6.2.3", "Dynamic factors and suction."),
            gb50666("9.2.2, 9.2.4, 9.1.3", "Dynamic factors, safety factors of inserts and slope of the slings."),
            statics,
        ),
        related=(
            "mechanical/C-4509",
            "mechanical/R-8302",
            "mechanical/R-8303",
            "mechanical/G-9306",
        ),
        formula=_formula,
    )
)
