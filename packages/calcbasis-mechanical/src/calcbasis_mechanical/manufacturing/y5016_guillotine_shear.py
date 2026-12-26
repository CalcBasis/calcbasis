"""mechanical/Y-5016 — shearing force of a guillotine with an inclined blade."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHEARING, SJTU

CALC_ID = "mechanical/Y-5016"


def _formula(v, ctx):
    thick, length, slope = v["thickness"], v["cut_length"], math.tan(math.radians(v["blade_angle"]))
    depth = v["penetration"] * thick
    active = length if slope * length <= depth else depth / slope
    line = v["force_factor"] * thick * v["shear_strength"] / 1000.0
    out = {
        "force": line * active,
        "straight_force": line * length,
        "force_ratio": active / length,
        "active_length": active,
        "blade_stroke": depth + length * slope,
        "work": line * length * depth / 1000.0,
    }
    if v["blade_angle"] > 6.0:
        ctx.warn("steep_blade", "Such a steep blade twists and bends the strip that is cut off.")
    if v["capacity"] is not None:
        out["capacity_use"] = out["force"] / v["capacity"]
        if out["capacity_use"] > 1.0:
            ctx.warn("shear_too_small", "The force is above that of the machine: a steeper blade lowers it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shearing force of a guillotine with an inclined blade",
        version="1.0.0",
        summary="Force, work and stroke of a plate shear whose upper blade is inclined, compared with a straight blade.",
        keywords=(
            "guillotine shear",
            "plate shear",
            "rake angle blade",
            "shearing force",
            "剪板机",
            "剪切力",
            "斜刃",
            "剪切角",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("cut_length", "Length of the cut.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Shear strength of the sheet.",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_angle",
                "Angle between upper and lower blade; 0 for parallel blades.",
                unit="deg",
                symbol="φ",
                hard_max=30.0,
                hard_min=0.0,
            ),
            Param(
                "penetration",
                "Depth over which the full force acts, over the thickness.",
                symbol="p",
                required=False,
                default=0.5,
                default_reason="gives the usual formula with half the thickness squared",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "force_factor",
                "Factor for worn blades and scatter.",
                symbol="K",
                required=False,
                default=1.3,
                default_reason="usual allowance for blanking",
                hard_max=3.0,
                hard_min=1.0,
            ),
            Param(
                "capacity",
                "Shearing force of the machine.",
                unit="kN",
                symbol="F_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force", "Shearing force.", "kN", "F"),
            Output("straight_force", "Force with parallel blades.", "kN", "F_0"),
            Output("force_ratio", "Force over that of parallel blades.", "1", "r_F"),
            Output("active_length", "Length of the plate that is being cut at one time.", "mm", "b_a"),
            Output("blade_stroke", "Stroke of the blade under load.", "mm", "s"),
            Output("work", "Work of one cut.", "kJ", "W"),
            Output("capacity_use", "Force over that of the machine.", "1", "u_F"),
        ),
        formulas=(
            "F_0 = K·b·t·τ",
            "b_a = min(b, p·t/tan φ)",
            "F = K·b_a·t·τ",
            "s = p·t + b·tan φ, W = F_0·p·t",
        ),
        assumptions=(
            "Each point of the plate resists with its full shear strength until the blade has gone through the penetration depth.",
        ),
        limitations=(
            "The force to bend the strip away and the hold-down force are not included.",
            "Machine plates give the capacity for a tensile strength near 450 MPa; compare forces, not thicknesses, for other steel.",
        ),
        sources=(
            SHEARING,
            SJTU,
        ),
        related=(
            "mechanical/Y-5006",
            "mechanical/Y-5001",
        ),
        formula=_formula,
    )
)
