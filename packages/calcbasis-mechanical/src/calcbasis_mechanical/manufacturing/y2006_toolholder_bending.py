"""mechanical/Y-2006 — bending of a turning tool holder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BENDING, rectangle_inertia

CALC_ID = "mechanical/Y-2006"


def _formula(v, ctx):
    b, h, arm, modulus = v["width"], v["height"], v["overhang"], v["elastic_modulus"] * 1000.0
    stress = 6.0 * arm / (b * h) * (v["cutting_force"] / h + v["feed_force"] / b)
    down = v["cutting_force"] * arm**3 / (3.0 * modulus * rectangle_inertia(b, h))
    out = {
        "stress": stress,
        "deflection": down,
        "side_deflection": v["feed_force"] * arm**3 / (3.0 * modulus * rectangle_inertia(h, b)),
        "stiffness": v["cutting_force"] / down,
    }
    if arm < h:
        ctx.warn("short_overhang", "The overhang is less than the height: beam theory gives too little deflection.")
    if v["allowed_stress"] is not None:
        out["utilization"] = stress / v["allowed_stress"]
        out["overhang_for_stress"] = arm * v["allowed_stress"] / stress
        if stress > v["allowed_stress"]:
            ctx.warn(
                "overstressed", "The stress is above the allowed one: shorten the overhang or take a larger holder."
            )
    if v["allowed_deflection"] is not None:
        out["overhang_for_deflection"] = arm * math.cbrt(v["allowed_deflection"] / down)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a turning tool holder",
        version="1.0.0",
        summary="Bending stress and tip deflection of a rectangular tool holder from cutting and feed force and overhang, with the largest overhang for an allowed stress and an allowed deflection.",
        keywords=(
            "toolholder deflection",
            "tool overhang",
            "tool shank bending",
            "lathe tool stress",
            "刀杆强度",
            "刀杆挠度",
            "刀具悬伸",
            "车刀伸出长度",
        ),
        inputs=(
            Param(
                "cutting_force",
                "Main cutting force at the tip.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_force",
                "Feed force at the tip, sideways on the holder.",
                unit="N",
                symbol="F_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "overhang",
                "Distance from the clamp to the tip.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the holder.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the holder.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "elastic_modulus",
                "Elastic modulus of the holder.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed bending stress of the holder.",
                unit="MPa",
                symbol="σ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_deflection",
                "Allowed deflection of the tip.",
                unit="mm",
                symbol="δ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stress", "Largest bending stress, in a corner of the section at the clamp.", "MPa", "σ"),
            Output("deflection", "Deflection of the tip in the direction of the cutting force.", "mm", "δ"),
            Output("side_deflection", "Deflection sideways.", "mm", "δ_f"),
            Output("stiffness", "Stiffness of the tip in the direction of the cutting force.", "N/mm", "k"),
            Output("utilization", "Stress over the allowed stress.", "1", "u"),
            Output("overhang_for_stress", "Largest overhang for the allowed stress.", "mm", "l_σ"),
            Output("overhang_for_deflection", "Largest overhang for the allowed deflection.", "mm", "l_δ"),
        ),
        formulas=(
            "σ = 6·F_c·l/(b·h²) + 6·F_f·l/(h·b²)",
            "δ = 4·F_c·l³/(E·b·h³), δ_f = 4·F_f·l³/(E·h·b³)",
            "k = F_c/δ, u = σ/σ_a",
            "l_σ = l·σ_a/σ, l_δ = l·(δ_a/δ)^(1/3)",
        ),
        assumptions=(
            "The holder is a straight bar of constant section, clamped rigidly.",
            "The compression from the passive force is small and left out.",
        ),
        limitations=(
            "The pocket for the insert weakens the head; check that section on its own if it stands outside the clamp.",
            "A static check; vibration can start at much lower loads.",
        ),
        sources=(BENDING,),
        related=(
            "mechanical/Y-2001",
            "mechanical/Y-2007",
        ),
        formula=_formula,
    )
)
