"""mechanical/R-9502 — Stiffness against weight of a tall concrete building: stability and second-order effects (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    gb55008,
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9502"


def _formula(v, ctx):
    frame = v["system"] == "frame"
    needs = ("storey_shear", "storey_drift", "storey_height") if frame else ("building_height",)
    missing = [n for n in needs if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a {'frame' if frame else 'building with walls'} also needs {', '.join(missing)}.",
            hint="A frame is checked storey by storey, a building with walls as a whole.",
        )
    weight = v["weight"]
    if frame:
        stiffness = v["storey_shear"] / (v["storey_drift"] / 1e3)
        ratio = stiffness * v["storey_height"] / weight
        least, free, soft = 10.0, 20.0, 1.0
    else:
        high = v["building_height"]
        given = v["bending_stiffness"] is not None
        pair = (v["top_load"], v["top_drift"])
        if given == (None not in pair) or (not given and None in pair):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give bending_stiffness, or top_load and top_drift.",
                hint="Give one of the two, not both.",
            )
        stiffness = v["bending_stiffness"] if given else 11.0 * v["top_load"] * high**4 / (120.0 * v["top_drift"] / 1e3)
        ratio = stiffness / (high**2 * weight)
        least, free, soft = 1.4, 2.7, 0.14
    if ratio <= 2.0 * soft * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the structure is far too soft for its weight (ratio {ratio:.3g}, at least {least:g} needed).",
            hint="Check the inputs or make the structure stiffer.",
        )
    if ratio < least * (1.0 - 1e-9):
        ctx.warn("unstable", "The ratio is below the limit for stability. Make the structure stiffer.")
    elif ratio < free * (1.0 - 1e-9):
        ctx.warn(
            "second_order",
            "The weight adds to drifts and moments. Raise them with the factors, or use a second-order analysis.",
        )
    return {
        "ratio": ratio,
        "stability_limit": least,
        "free_limit": free,
        "utilization": 100.0 * least / ratio,
        "drift_factor": 1.0 / (1.0 - soft / ratio),
        "force_factor": 1.0 / (1.0 - 2.0 * soft / ratio),
        **({"storey_stiffness": stiffness} if frame else {"used_stiffness": stiffness}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness against weight of a tall concrete building: stability and second-order effects (JGJ 3)",
        version="1.0.0",
        summary="Ratio of the lateral stiffness to the weight of a building with walls or of one storey of a frame, the limits for stability and for leaving out second-order effects, and the factors that raise drifts and moments, to JGJ 3, 5.4.",
        keywords=(
            "stiffness to weight ratio",
            "overall stability",
            "P-delta",
            "second-order effects",
            "tall building",
            "JGJ 3",
            "刚重比",
            "整体稳定",
            "重力二阶效应",
            "等效侧向刚度",
        ),
        inputs=(
            Param(
                "system",
                "frame for a frame without walls, walls for buildings with walls, with frames and walls, or with tubes.",
                kind="choice",
                choices=("frame", "walls"),
            ),
            positive(
                "weight",
                "Design weight, 1.2 times the dead load and 1.4 times the live load: of the whole building with walls, or of the storey and all above it in a frame.",
                "kN",
                "G",
            ),
            positive("building_height", "Height of the building with walls.", "m", "H", False),
            positive(
                "bending_stiffness",
                "Elastic lateral stiffness of the building as a cantilever, about one main axis.",
                "kN*m**2",
                "EJ_d",
                False,
            ),
            positive(
                "top_load",
                "Largest value, at the top, of a triangular side load. With top_drift it gives the stiffness.",
                "kN/m",
                "q",
                False,
            ),
            positive("top_drift", "Elastic drift of the top under that load.", "mm", "u", False),
            positive("storey_shear", "Shear force of the storey of a frame.", "kN", "V_i", False),
            positive("storey_drift", "Its elastic storey drift.", "mm", "Δ_i", False),
            positive("storey_height", "Height of the storey of a frame.", "m", "h_i", False),
        ),
        outputs=(
            Output("ratio", "Stiffness over weight.", "1", "r"),
            Output("stability_limit", "Least ratio for stability.", "1", "r_1"),
            Output("free_limit", "Ratio from which second-order effects may be left out.", "1", "r_2"),
            Output("utilization", "Limit for stability against the ratio.", "percent", "η"),
            Output("drift_factor", "Factor for drifts.", "1", "F_1"),
            Output("force_factor", "Factor for moments and shear forces.", "1", "F_2"),
            Output("used_stiffness", "Lateral stiffness of the building.", "kN*m**2", "EJ"),
            Output("storey_stiffness", "Lateral stiffness of the storey.", "kN/m", "D_i"),
        ),
        formulas=(
            "With walls: r = EJ_d/(H²·G), r_1 = 1.4, r_2 = 2.7",
            "EJ_d = 11·q·H⁴/(120·u) if it is not given",
            "Frame, each storey: r = D_i·h_i/G, D_i = V_i/Δ_i, r_1 = 10, r_2 = 20",
            "With walls: F_1 = 1/(1 − 0.14/r), F_2 = 1/(1 − 0.28/r)",
            "Frame: F_1 = 1/(1 − 1/r), F_2 = 1/(1 − 2/r)",
        ),
        assumptions=("Elastic stiffness is used. The factor for forces counts half of it, for cracks.",),
        limitations=(
            SCOPE_WALL,
            "GB 55008-2021 took the place of clause 5.4.4 in April 2022. It asks for a check of the overall stability but gives no number, so the limits 1.4 and 10 of JGJ 3 are kept here.",
            "JGJ 3 sets the design weight with the factors 1.2 and 1.4. The factors 1.3 and 1.5 of GB 55001 make the check stricter.",
            "Check both main directions, and each storey of a frame.",
            "The formula with the triangular load fits buildings that are even over their height.",
        ),
        sources=(
            jgj3("5.4.1 to 5.4.4", "Limits of the ratio and the factors for second-order effects."),
            gb55008("4.3.5", "Asks for a check of the overall stability."),
        ),
        related=(
            "mechanical/L-8111",
            "mechanical/R-9501",
            "mechanical/R-9508",
            "mechanical/R-5301",
        ),
        formula=_formula,
    )
)
