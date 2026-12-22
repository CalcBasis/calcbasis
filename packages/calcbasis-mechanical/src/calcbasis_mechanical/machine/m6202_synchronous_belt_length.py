"""mechanical/M-6202 — teeth, length and centre distance of a synchronous belt drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import GEOMETRY, centre_distance, check_apart, exactly_one, length, positive, whole, wraps

CALC_ID = "mechanical/M-6202"

TOOTHED = Source(
    title="Synchronous belt on toothed pulleys",
    license_status="own_derivation",
    note="The pitch line of the belt lies on the pitch circles d = p·z/π, and the belt length is a whole number of "
    "pitches.",
)


def _formula(v, ctx):
    pitch = v["pitch"]
    first = whole(CALC_ID, v["teeth_1"], "the number of teeth of pulley 1", 1)
    second = whole(CALC_ID, v["teeth_2"], "the number of teeth of pulley 2", 1)
    small, large = (pitch * z / math.pi for z in sorted((first, second)))
    if exactly_one(CALC_ID, v, "centre_distance", "belt_teeth") == "belt_teeth":
        teeth = whole(CALC_ID, v["belt_teeth"], "the number of teeth of the belt", 1)
        wanted = float(teeth)
    else:
        check_apart(CALC_ID, small, large, v["centre_distance"])
        wanted = length(small, large, v["centre_distance"]) / pitch
        teeth = math.ceil(wanted - 1e-9) if v["rounding"] == "longer" else math.floor(wanted + 1e-9)
    centre = centre_distance(CALC_ID, small, large, teeth * pitch)
    wrap = wraps(small, large, centre)[0]
    return {
        "belt_teeth_result": float(teeth),
        "belt_length": teeth * pitch,
        "centre_distance_result": centre,
        "teeth_in_mesh": float(math.floor(min(first, second) * wrap / (2.0 * math.pi) + 1e-9)),
        "pitch_diameter_1": pitch * first / math.pi,
        "pitch_diameter_2": pitch * second / math.pi,
        "wrap_small": math.degrees(wrap),
        "speed_ratio": second / first,
        "belt_teeth_exact": wanted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Synchronous belt: teeth, length and centre distance",
        version="1.0.0",
        summary=(
            "Geometry of a timing belt drive with two pulleys: belt teeth and length for a wanted centre distance, or the "
            "centre distance for a belt, with pitch diameters, arc of contact and teeth in mesh."
        ),
        keywords=(
            "timing belt",
            "synchronous belt",
            "toothed belt",
            "belt teeth",
            "teeth in mesh",
            "HTD GT2 belt length",
            "pitch diameter of pulley",
            "centre distance",
            "同步带",
            "同步带长度",
            "同步带齿数",
            "啮合齿数",
            "中心距",
            "节圆直径",
        ),
        inputs=(
            positive("pitch", "Pitch of the belt teeth, for example 2, 5 or 8 mm.", "mm", "p"),
            positive("teeth_1", "Teeth of the driving pulley.", None, "z_1"),
            positive("teeth_2", "Teeth of the driven pulley.", None, "z_2"),
            positive(
                "centre_distance", "Centre distance wanted. Give this or the belt teeth.", "mm", "C", required=False
            ),
            positive("belt_teeth", "Teeth of the belt.", None, "z_b", required=False),
            Param(
                "rounding",
                "Which belt to take when the wanted centre distance falls between two: longer or shorter.",
                kind="choice",
                choices=("longer", "shorter"),
                default="longer",
                default_reason="the centre distance does not get smaller than wanted",
            ),
        ),
        outputs=(
            Output("belt_teeth_result", "Teeth of the belt.", "1", "z_b"),
            Output("belt_length", "Pitch length of the belt.", "mm", "L"),
            Output("centre_distance_result", "Centre distance with this belt.", "mm", "C"),
            Output("teeth_in_mesh", "Whole teeth in mesh on the small pulley.", "1", "z_e"),
            Output("pitch_diameter_1", "Pitch diameter of the driving pulley.", "mm", "d_1"),
            Output("pitch_diameter_2", "Pitch diameter of the driven pulley.", "mm", "d_2"),
            Output("wrap_small", "Arc of contact on the small pulley.", "deg", "β"),
            Output("speed_ratio", "Speed ratio.", "1", "i"),
            Output("belt_teeth_exact", "Belt teeth before rounding.", "1", "L/p", intermediate=True),
        ),
        formulas=(
            "d_1 = p·z_1/π, d_2 = p·z_2/π",
            "sin γ = |d_2 − d_1|/(2·C)",
            "L = 2·C·cos γ + π·(d_1 + d_2)/2 + γ·|d_2 − d_1|",
            "z_b = L/p, rounded to a whole number",
            "β = 180° − 2·γ, z_e = z_min·β/360°, rounded down",
        ),
        assumptions=(
            "The pitch line of the belt follows the pitch circle; that it runs as a polygon over the teeth is left out.",
            "No idlers; use mechanical/M-6002 with the pitch diameters for a drive with idlers.",
        ),
        limitations=(
            "Belt makers offer only certain lengths; repeat the calculation with the teeth of a belt on offer.",
            "Leave room to fit and tighten the belt.",
            "Small pulleys and few teeth in mesh lower the load a belt can carry; see the rules of the maker.",
        ),
        sources=(TOOTHED, GEOMETRY),
        related=("mechanical/M-6001", "mechanical/M-6002", "mechanical/M-6303"),
        formula=_formula,
    )
)
