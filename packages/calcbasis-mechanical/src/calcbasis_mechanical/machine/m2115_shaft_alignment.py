"""mechanical/M-2115 — shaft alignment from dial readings, with shims and thermal growth."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-2115"
DIALS = Source(
    title="Two shafts turned together with a dial between them",
    license_status="own_derivation",
    note="A dial that is carried by one shaft around the rim of the other changes by twice the offset between top and bottom. A dial on the face "
    "changes by its circle times the slope. Both together, or two rims some distance apart, give the line of one axis against the other.",
)


def _reading(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False)


def _growth(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, default=0.0, default_reason="not considered")


def _formula(v, ctx):
    front, rear = v["front_distance"], v["rear_distance"]
    if rear <= front:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rear feet are not behind the front feet.",
            hint="Both distances start at the coupling plane; the rear feet are farther away.",
        )
    need(CALC_ID, v, "both methods", "rim_reading")
    offset = -(v["rim_reading"] - v["rim_sag"]) / 2.0
    if v["method"] == "rim_and_face":
        need(CALC_ID, v, "the rim and face method", "face_reading", "face_diameter")
        slope = -v["face_reading"] / v["face_diameter"]
    else:
        need(CALC_ID, v, "the reverse dial method", "reverse_reading", "dial_distance")
        behind = (v["reverse_reading"] - v["rim_sag"]) / 2.0
        slope = (offset - behind) / v["dial_distance"]
    feet = [offset + slope * x for x in (front, rear)]
    grow = (v["front_growth"], v["rear_growth"])
    target = [v["fixed_growth"] - g for g in grow]
    hot = [y + g - v["fixed_growth"] for y, g in zip(feet, grow, strict=True)]
    hot_slope = (hot[1] - hot[0]) / (rear - front)
    out = {
        "offset": offset,
        "slope": 1e3 * slope,
        "front_position": feet[0],
        "rear_position": feet[1],
        "front_shim": target[0] - feet[0],
        "rear_shim": target[1] - feet[1],
        "hot_offset": hot[0] - hot_slope * front,
        "hot_slope": 1e3 * hot_slope,
    }
    bad = []
    if v["allowed_offset"] is not None and abs(out["hot_offset"]) > v["allowed_offset"]:
        bad.append("offset")
    if v["allowed_slope"] is not None and abs(out["hot_slope"]) > v["allowed_slope"]:
        bad.append("angle")
    if bad:
        ctx.warn(
            "not_aligned",
            f"The {' and the '.join(bad)} at working temperature is too large. Move the feet as calculated.",
        )
    if min(out["front_shim"], out["rear_shim"]) < 0.0:
        ctx.warn(
            "take_shims_out",
            "A negative shim has to be taken out. If there is none under the foot, raise the other machine.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft alignment: shims from dial readings and thermal growth",
        version="1.0.0",
        summary="Offset and angle between two coupled shafts from rim and face or reverse dial readings, the shims under the front and rear feet, "
        "and the cold position that comes into line when the machines are warm.",
        keywords=(
            "shaft alignment",
            "rim and face",
            "reverse dial indicator",
            "shim calculation",
            "coupling alignment",
            "thermal growth offset",
            "indicator sag",
            "轴对中",
            "联轴器找正",
            "垫片厚度",
            "双表法",
            "百分表找正",
            "热态补偿",
            "电机垫片",
        ),
        inputs=(
            Param(
                "method",
                "rim_and_face: rim and face of the moved coupling half. reverse_dials: the rim of each half.",
                kind="choice",
                symbol="method",
                choices=("rim_and_face", "reverse_dials"),
            ),
            _reading(
                "rim_reading",
                "Rim of the moved shaft, dial carried by the fixed shaft: reading at the bottom after zero at the top; pressed in is plus.",
                "R_m",
            ),
            _reading(
                "face_reading",
                "Face of the moved half towards the fixed one: reading at the bottom after zero at the top.",
                "R_f",
            ),
            optional("face_diameter", "Diameter of the circle of the face dial.", "mm", "D_f"),
            _reading(
                "reverse_reading",
                "Rim of the fixed shaft, dial carried by the moved shaft: bottom after zero at the top.",
                "R_r",
            ),
            optional("dial_distance", "Distance between the planes of both rim dials.", "mm", "a"),
            Param(
                "rim_sag",
                "Reading of the bracket on a stiff bar, bottom after zero at the top; it is minus.",
                unit="mm",
                symbol="R_s",
                default=0.0,
                default_reason="stiff bracket",
                hard_max=0.0,
            ),
            positive(
                "front_distance", "From the plane of the rim dial on the moved shaft to its front feet.", "mm", "l_1"
            ),
            positive("rear_distance", "From this plane to the rear feet.", "mm", "l_2"),
            _growth("fixed_growth", "Rise of the fixed shaft from standstill to working temperature.", "g_0"),
            _growth("front_growth", "Rise of the moved shaft at the front feet.", "g_1"),
            _growth("rear_growth", "Rise of the moved shaft at the rear feet.", "g_2"),
            optional("allowed_offset", "Largest offset at the coupling.", "mm", "y_zul"),
            optional("allowed_slope", "Largest slope between the shafts.", "mm/m", "s_zul"),
        ),
        outputs=(
            Output("front_shim", "Shim to add under the front feet; minus means to take out.", "mm", "h_1"),
            Output("rear_shim", "Shim to add under the rear feet.", "mm", "h_2"),
            Output(
                "offset",
                "Height of the moved shaft over the fixed one in the plane of the rim dial, cold.",
                "mm",
                "y_0",
            ),
            Output("slope", "Rise of the moved shaft away from the coupling, cold.", "mm/m", "s"),
            Output("front_position", "Height of the moved shaft at the front feet, cold.", "mm", "y_1"),
            Output("rear_position", "Height of the moved shaft at the rear feet, cold.", "mm", "y_2"),
            Output("hot_offset", "Offset at working temperature without new shims.", "mm", "y_h"),
            Output("hot_slope", "Slope at working temperature without new shims.", "mm/m", "s_h"),
        ),
        formulas=(
            "y_0 = −(R_m − R_s)/2",
            "rim and face: s = −R_f/D_f",
            "reverse dials: s = [y_0 − (R_r − R_s)/2]/a",
            "y_1 = y_0 + s·l_1, y_2 = y_0 + s·l_2",
            "h_1 = g_0 − g_1 − y_1, h_2 = g_0 − g_2 − y_2",
            "s_h = s + (g_2 − g_1)/(l_2 − l_1), y_h = y_1 + g_1 − g_0 − s_h·l_1",
        ),
        assumptions=(
            "Both shafts are turned together, so that round and square errors of the halves drop out.",
            "The shafts have no axial play while the face is read, and no foot is soft.",
        ),
        limitations=(
            "For the side direction enter the side readings in the same way and leave the growth at zero; the shims are then sideways moves.",
            "Allowed misalignment comes from the maker of the coupling.",
        ),
        sources=(DIALS,),
        related=("mechanical/M-2116", "mechanical/M-7010"),
        formula=_formula,
    )
)
