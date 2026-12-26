"""mechanical/Y-2403 — bending stress at the root of a broach tooth."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import TOOTH_BEAM

CALC_ID = "mechanical/Y-2403"


def _formula(v, ctx):
    line = v["specific_force"] * v["rise"]
    lever = 6.0 * v["stress_factor"] * v["tooth_height"] / v["root_thickness"] ** 2
    out = {"line_force": line, "root_stress": line * lever}
    if v["allowable_stress"] is not None:
        out["safety"] = v["allowable_stress"] / (line * lever)
        out["largest_rise"] = v["allowable_stress"] / (v["specific_force"] * lever)
        if out["safety"] < 1.0 - 1e-9:
            ctx.warn(
                "tooth_too_weak",
                "The root is loaded above the allowable stress: cut the rise or make the tooth thicker.",
            )
    if v["tooth_height"] < v["root_thickness"]:
        ctx.warn(
            "short_tooth",
            "The tooth is shorter than it is thick, so it is not a slender beam: the stress is an estimate.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending stress at the root of a broach tooth",
        version="1.0.0",
        summary="Bending stress at the root of a broach tooth from the rise per tooth and the specific cutting force, with the largest rise that the tooth can carry.",
        keywords=(
            "broach tooth",
            "root stress",
            "rise per tooth",
            "tooth strength",
            "拉刀",
            "齿根应力",
            "齿升量",
            "刀齿强度",
        ),
        inputs=(
            Param("rise", "Rise per tooth.", unit="mm", symbol="f_z", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "specific_force",
                "Specific cutting force at this chip thickness.",
                unit="MPa",
                symbol="k_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_height",
                "Height of the tooth from the root to the edge.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "root_thickness",
                "Thickness of the tooth at its root.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_factor",
                "Factor for the notch at the root.",
                symbol="K_t",
                required=False,
                default=1.0,
                default_reason="no notch effect",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress at the root.",
                unit="MPa",
                symbol="σ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("line_force", "Cutting force per millimetre of edge.", "N/mm", "q"),
            Output("root_stress", "Bending stress at the root.", "MPa", "σ"),
            Output("safety", "Allowable stress over the stress.", "1", "S"),
            Output("largest_rise", "Rise per tooth at the allowable stress.", "mm", "f_x"),
        ),
        formulas=(
            "q = k_c·f_z",
            "σ = K_t·6·q·h/t²",
            "f_x = σ_a·t²/(6·K_t·k_c·h)",
        ),
        assumptions=(
            "The whole force acts at the edge, square to the tooth.",
            "The tooth is a beam that is held at its root.",
        ),
        limitations=(
            "A chip that packs the gullet loads the tooth many times more: check mechanical/Y-2404 first.",
            "The specific cutting force grows at small chip thicknesses.",
        ),
        sources=(TOOTH_BEAM,),
        related=(
            "mechanical/Y-2401",
            "mechanical/Y-2404",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
