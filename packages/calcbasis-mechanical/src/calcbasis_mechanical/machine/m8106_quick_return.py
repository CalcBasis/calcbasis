"""mechanical/M-8106 — quick return: time ratio of slotted arm, crank rocker and offset slider crank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._linkage import closes, dead_centres, turns

CALC_ID = "mechanical/M-8106"

QUICK_RETURN = Source(
    title="Dead centres of quick-return mechanisms",
    license_status="own_derivation",
    note="The output turns back where crank and coupler lie in one line, or where the slotted arm touches the crank circle. The "
    "crank angles between these positions give the time ratio.",
)
NEEDS = {
    "slotted_arm": ("frame_length",),
    "crank_rocker": ("crank_length", "coupler_length", "output_length", "frame_length"),
    "offset_slider": ("crank_length", "coupler_length", "offset"),
}
ALL = ("crank_length", "coupler_length", "output_length", "frame_length", "offset", "time_ratio")


def _formula(v, ctx):
    kind = v["mechanism"]
    missing = [name for name in NEEDS[kind] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint=f"Give {', '.join(missing)}."
        )
    allowed = NEEDS[kind] + (("crank_length", "time_ratio", "output_length") if kind == "slotted_arm" else ())
    extra = [name for name in ALL if name not in allowed and v[name] is not None]
    if extra:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: {kind} does not use {', '.join(extra)}.",
            hint=f"Leave out {', '.join(extra)}.",
        )
    result = {"slotted_arm": _slotted, "crank_rocker": _rocker, "offset_slider": _offset}[kind](v)
    lead = result["lead_angle"]
    result["actual_time_ratio"] = (180.0 + lead) / (180.0 - lead)
    if v["speed"] is not None:
        turn = 60.0 / v["speed"]
        result["working_time"] = turn * (180.0 + lead) / 360.0
        result["return_time"] = turn * (180.0 - lead) / 360.0
        if "stroke" in result:
            result["working_speed"] = result["stroke"] / result["working_time"] / 1000.0
            result["return_speed"] = result["stroke"] / result["return_time"] / 1000.0
    if lead < 1e-6:
        ctx.warn("no_quick_return", "Both strokes take the same time with these dimensions.")
    return result


def _slotted(v) -> dict:
    d, r, ratio = v["frame_length"], v["crank_length"], v["time_ratio"]
    if (r is None) == (ratio is None):
        raise CalcError(
            "missing_input" if r is None else "conflicting_inputs",
            f"{CALC_ID}: slotted_arm takes exactly one of crank_length and time_ratio.",
            hint="Give the crank length, or the wanted time ratio to get the crank length.",
        )
    result = {}
    if r is None:
        r = d * math.sin(math.radians(90.0 * (ratio - 1.0) / (ratio + 1.0)))
        result["required_crank"] = r
    if r >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with a crank of {r:g} mm the arm turns round instead of swinging.",
            hint=f"The crank has to be shorter than the distance of the pivots, {d:g} mm.",
        )
    lead = 2.0 * math.degrees(math.asin(r / d))
    result.update({"lead_angle": lead, "swing": lead})
    if v["output_length"] is not None:
        result["stroke"] = 2.0 * v["output_length"] * r / d
    return result


def _rocker(v) -> dict:
    a, b, c, d = v["crank_length"], v["coupler_length"], v["output_length"], v["frame_length"]
    closes(CALC_ID, (a, b, c, d))
    if not turns(a, b, c, d) or turns(c, b, a, d):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: this linkage is not a crank rocker.",
            hint="The crank has to be the shortest bar, and shortest plus longest bar must not exceed the other two together.",
        )

    def angle(side: float, opposite: float) -> float:
        return math.degrees(math.acos(min(1.0, max(-1.0, (side**2 + d**2 - opposite**2) / (2.0 * side * d)))))

    def rocker(side: float) -> float:
        return math.degrees(math.acos(min(1.0, max(-1.0, (c**2 + d**2 - side**2) / (2.0 * c * d)))))

    # crank angle at the outer end (crank and coupler stretched) and at the inner end (folded, half a turn further)
    lead = abs(angle(b - a, c) - angle(b + a, c))
    return {"lead_angle": lead, "swing": rocker(b + a) - rocker(b - a)}


def _offset(v) -> dict:
    r, rod, offset = v["crank_length"], v["coupler_length"], abs(v["offset"])
    outer, inner = dead_centres(CALC_ID, r, rod, offset)
    lead = math.degrees(math.acos(offset / (rod + r)) - math.acos(offset / (rod - r)))
    return {"lead_angle": lead, "stroke": outer - inner}


register(
    Calculation(
        id=CALC_ID,
        name="Quick-return mechanism: time ratio and stroke",
        version="1.0.0",
        summary=(
            "Time ratio, swing or stroke and stroke times of a crank with slotted arm, a crank rocker or an offset slider crank."
        ),
        keywords=(
            "quick return",
            "time ratio",
            "shaper mechanism",
            "slotted lever",
            "急回机构",
            "行程速比系数",
            "极位夹角",
            "牛头刨床",
        ),
        inputs=(
            Param(
                "mechanism",
                "slotted_arm: crank pin slides in a swinging arm (shaper). crank_rocker: four-bar linkage. offset_slider: slider "
                "crank with offset.",
                kind="choice",
                choices=("slotted_arm", "crank_rocker", "offset_slider"),
            ),
            positive("crank_length", "Length of the crank.", "mm", "a", required=False),
            positive("coupler_length", "Length of coupler or connecting rod.", "mm", "b", required=False),
            positive(
                "output_length",
                "Length of the rocker; for the slotted arm its length up to the tool slide.",
                "mm",
                "c",
                required=False,
            ),
            positive("frame_length", "Distance of the fixed pivots.", "mm", "d", required=False),
            Param("offset", "Offset of the slider line from the crank centre.", unit="mm", symbol="e", required=False),
            Param(
                "time_ratio",
                "Wanted time ratio of working and return stroke (slotted arm only), in place of the crank.",
                symbol="K_s",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            positive("speed", "Speed of the crank.", "rpm", "n", required=False),
        ),
        outputs=(
            Output("actual_time_ratio", "Time of the slow stroke over time of the fast stroke.", "1", "K"),
            Output("lead_angle", "Half the difference of the crank angles of both strokes.", "deg", "θ"),
            Output("swing", "Swing of the arm.", "deg", "ψ"),
            Output("stroke", "Stroke of the slider or of the end of the slotted arm.", "mm", "H"),
            Output("required_crank", "Crank length for the wanted time ratio.", "mm", "a_req"),
            Output("working_time", "Time of the slow stroke.", "s", "t_1"),
            Output("return_time", "Time of the fast stroke.", "s", "t_2"),
            Output("working_speed", "Mean speed of the slow stroke.", "m/s", "v_1"),
            Output("return_speed", "Mean speed of the fast stroke.", "m/s", "v_2"),
        ),
        formulas=(
            "K = (180° + θ)/(180° − θ), θ = 180°·(K − 1)/(K + 1)",
            "slotted arm: θ = ψ = 2·arcsin(a/d), H = 2·c·a/d, a_req = d·sin(θ/2)",
            "crank rocker: θ = |A(b − a) − A(b + a)|, A(u) = arccos((u² + d² − c²)/(2·d·u))",
            "ψ = arccos((c² + d² − (b + a)²)/(2·c·d)) − arccos((c² + d² − (b − a)²)/(2·c·d))",
            "offset slider: θ = arccos(e/(b + a)) − arccos(e/(b − a))",
            "offset slider: H = √((b + a)² − e²) − √((b − a)² − e²)",
            "t_1 = (60/n)·(180° + θ)/360°, t_2 = (60/n)·(180° − θ)/360°, v_1 = H/t_1, v_2 = H/t_2",
        ),
        assumptions=("The crank turns at constant speed in the direction that makes the working stroke the slow one.",),
        limitations=("The speed changes during a stroke; the speeds here are mean values.",),
        sources=(QUICK_RETURN,),
        related=("mechanical/M-8102", "mechanical/M-8104"),
        formula=_formula,
    )
)
