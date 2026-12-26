"""mechanical/Y-4208 — distortion of a thin ring in a jaw chuck."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RING, rectangle_inertia, scope_error

CALC_ID = "mechanical/Y-4208"


def _formula(v, ctx):
    radius, wall, width = v["mean_diameter"] / 2.0, v["wall"], v["length"]
    if wall > radius / 5.0:
        raise scope_error(
            CALC_ID, "the wall is more than a tenth of the mean diameter.", "Such a ring is too thick for this formula."
        )
    half = math.pi / v["jaws"]
    load, sine, cosine = v["clamping_force"] / v["jaws"], math.sin(half), math.cos(half)
    base = load * radius**3 / (4.0 * v["elastic_modulus"] * 1000.0 * rectangle_inertia(width, wall)) * 1000.0
    inward = base * ((half + sine * cosine) / sine**2 - 2.0 / half)
    outward = base * (2.0 / half - 1.0 / sine - half * cosine / sine**2)
    bend = 3.0 * load * radius / (width * wall**2)
    out = {
        "inward": inward,
        "outward": outward,
        "roundness_error": inward + outward,
        "jaw_stress": bend * (1.0 / half - cosine / sine),
        "middle_stress": bend * (1.0 / sine - 1.0 / half),
    }
    if v["jaws"] > 24:
        ctx.warn("many_jaws", "With so many points shear and compression of the wall count more than this bending.")
    if v["allowed_error"] is not None:
        out["error_use"] = (inward + outward) / v["allowed_error"]
        out["largest_force"] = v["clamping_force"] / out["error_use"]
        if out["error_use"] > 1.0:
            ctx.warn(
                "distortion_too_large",
                "The error is more than allowed: use wide soft jaws, a collet or axial clamping.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distortion of a thin ring in a jaw chuck",
        version="1.0.0",
        summary="How far a thin ring is pressed in at the jaws and bulges between them, the out-of-roundness that stays after boring and unclamping, and the bending stress.",
        keywords=(
            "thin wall",
            "chuck distortion",
            "out of roundness",
            "ring",
            "薄壁件",
            "夹紧变形",
            "圆度误差",
            "三爪卡盘",
        ),
        inputs=(
            Param(
                "mean_diameter",
                "Mean diameter of the ring.",
                unit="mm",
                symbol="D_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Wall thickness.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the ring that takes part, at most its full length.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the material.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clamping_force",
                "Total clamping force of all jaws.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "jaws",
                "Number of points where the ring is pressed.",
                symbol="j",
                required=False,
                default=3,
                default_reason="three-jaw chuck",
                hard_max=100.0,
                hard_min=2.0,
                whole=True,
            ),
            Param(
                "allowed_error",
                "Out-of-roundness allowed, as difference of the radii.",
                unit="um",
                symbol="e_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inward", "Movement of the wall inwards at a jaw.", "um", "δ_1"),
            Output("outward", "Movement of the wall outwards between two jaws.", "um", "δ_2"),
            Output("roundness_error", "Difference of the radii after boring round and unclamping.", "um", "e"),
            Output("jaw_stress", "Bending stress in the wall at a jaw.", "MPa", "σ_1"),
            Output("middle_stress", "Bending stress in the wall between two jaws.", "MPa", "σ_2"),
            Output("largest_force", "Total clamping force at which the allowed error is reached.", "N", "F_a"),
            Output("error_use", "Error over the allowed one.", "1", "u_e"),
        ),
        formulas=(
            "θ = π/j, W = F/j, R = D_m/2, I = b·s³/12",
            "δ_1 = W·R³/(4·E·I)·((θ + sin θ·cos θ)/sin² θ − 2/θ)",
            "δ_2 = W·R³/(4·E·I)·(2/θ − 1/sin θ − θ·cos θ/sin² θ)",
            "e = δ_1 + δ_2",
            "σ_1 = 3·W·R/(b·s²)·(1/θ − cot θ), σ_2 = 3·W·R/(b·s²)·(1/sin θ − 1/θ)",
        ),
        assumptions=(
            "The jaws press on narrow lines, evenly spaced and equally hard.",
            "The bore is cut perfectly round while the ring is clamped and the ring springs back elastically.",
            "The whole length given bends alike.",
        ),
        limitations=(
            "Wide jaws that fit the diameter distort the ring much less; this is the upper bound.",
            "The stress leaves out the small ring compression.",
        ),
        sources=(RING,),
        related=(
            "mechanical/Y-4201",
            "mechanical/Y-2004",
        ),
        formula=_formula,
    )
)
