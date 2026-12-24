"""mechanical/K-3307 — corner loads of a four-wheel crane on uneven rails."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3307"


def _formula(v, ctx):
    weight = v["mass"] * GRAVITY
    gauge, base = v["gauge"], v["wheel_base"]
    across = v["offset_across"] / gauge
    along = v["offset_along"] / base
    flat = [
        weight * (0.5 + side * across) * (0.5 + end * along)
        for side, end in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))
    ]
    # corner loads of a stiff frame on four equal springs: plane distribution, no twist
    twist = weight * across * along
    flat = [f - s * twist for f, s in zip(flat, (1.0, -1.0, 1.0, -1.0), strict=True)]
    if min(flat) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a corner lifts even on flat rails.",
            hint="Move the center of the weight closer to the middle.",
        )
    soft = 4.0 / v["corner_stiffness"] + v["frame_softness"]  # mm/kN
    shift = v["rail_error"] / soft
    # corner 1 on the raised rail and its diagonal partner gain load
    low = min(flat[1], flat[3]) if shift >= 0.0 else min(flat[0], flat[2])
    moved = max(-low, min(low, shift))
    loads = [f + s * moved for f, s in zip(flat, (1.0, -1.0, 1.0, -1.0), strict=True)]
    if abs(shift) > low * (1.0 + 1e-9):
        ctx.warn("wheel_lifts", "One corner lifts off its rail. The crane stands on three corners.")
    return {
        "weight": weight,
        "first_load": loads[0],
        "second_load": loads[1],
        "third_load": loads[2],
        "fourth_load": loads[3],
        "load_shift": moved,
        "largest_load": max(loads),
        "increase": 100.0 * (max(loads) / max(flat) - 1.0),
        "lifting_error": low * soft,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane or trolley on uneven rails: corner loads",
        version="1.0.0",
        summary="Loads of the four corners of a crane or trolley when one rail point is too high or too low, with soft wheels, rails and frame, and the height error at which a corner lifts.",
        keywords=(
            "uneven rail wheel load",
            "four wheel crane one wheel lifts",
            "trolley frame stiffness wheel load",
            "rail height error crane",
            "四支点 轮压 轨道高差",
            "小车 三条腿 车轮悬空",
            "轨道高低差 轮压 分配",
        ),
        inputs=(
            positive("mass", "Mass on the four corners.", "t", "m"),
            positive("gauge", "Distance of the rails.", "m", "S"),
            positive("wheel_base", "Distance of the corners along the rail.", "m", "B"),
            Param(
                "offset_across",
                "Center of the mass from the middle, toward corners 2 and 3.",
                unit="m",
                symbol="e_x",
                default=0.0,
                default_reason="in the middle",
            ),
            Param(
                "offset_along",
                "Center of the mass from the middle, toward corners 3 and 4.",
                unit="m",
                symbol="e_y",
                default=0.0,
                default_reason="in the middle",
            ),
            Param("rail_error", "Height error of the rail at corner 1. Negative: too low.", unit="mm", symbol="δ"),
            positive("corner_stiffness", "Stiffness of one corner: wheel, rail and girder below.", "kN/mm", "c"),
            optional_zero(
                "frame_softness",
                "Deflection of one corner of the frame for one kilonewton, with the other three held.",
                "mm/kN",
                "f",
                "stiff frame",
            ),
        ),
        outputs=(
            Output("weight", "Weight.", "kN", "G"),
            Output("first_load", "Load of corner 1, at the height error.", "kN", "R_1"),
            Output("second_load", "Load of corner 2, across from it on the other rail.", "kN", "R_2"),
            Output("third_load", "Load of corner 3, on the diagonal.", "kN", "R_3"),
            Output("fourth_load", "Load of corner 4, on the same rail as corner 1.", "kN", "R_4"),
            Output("load_shift", "Load that each corner gains or loses.", "kN", "X"),
            Output("largest_load", "Largest corner load.", "kN", "R_max"),
            Output("increase", "Growth of the largest corner load.", "percent", "p"),
            Output("lifting_error", "Height error at which a corner lifts.", "mm", "δ_0"),
        ),
        formulas=(
            "G = m·g, R_i0 = G·(1/4 ± e_x/(2·S) ± e_y/(2·B))",
            "X = δ/(4/c + f), not more than the smaller load that gets less",
            "R_1 = R_10 + X, R_3 = R_30 + X, R_2 = R_20 − X, R_4 = R_40 − X",
            "δ_0 = min(R_20, R_40)·(4/c + f) for δ > 0, min(R_10, R_30)·(4/c + f) for δ < 0",
        ),
        assumptions=(
            "All four corners are equally stiff, and the four corners form a rectangle.",
            "On flat rails the frame stays plane, so the loads follow a plane.",
        ),
        limitations=(
            "A very soft frame spreads an offset load in another way than a plane.",
            "Corners with two or more wheels need balanced trucks, or each wheel counts for itself.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3305",
            "mechanical/K-3308",
            "mechanical/K-3306",
            "mechanical/K-3411",
            "mechanical/K-3301",
        ),
        formula=_formula,
    )
)
