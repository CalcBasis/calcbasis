"""mechanical/Y-2501 — gear hobbing time in one or two cuts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ENDOY, need, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2501"


FINISH = ("finishing_depth", "finishing_speed", "finishing_feed")


def _formula(v, ctx):
    z, k, d = v["teeth"], v["starts"], v["hob_diameter"]
    outside, depth, helix = v["outside_diameter"], v["tooth_depth"], math.radians(v["helix_angle"])
    if depth >= min(d, outside) / 2.0:
        raise scope_error(CALC_ID, "the teeth are deeper than the radius of gear or hob.", "Check the tooth depth.")
    if v["addendum"] > depth:
        raise scope_error(CALC_ID, "the addendum is more than the whole depth.", "Check the tooth depth.")
    two = any(v[x] is not None for x in FINISH)
    first = depth
    if two:
        need(CALC_ID, v, FINISH, "a second cut")
        first = depth - v["finishing_depth"]
        if first <= 0.0:
            raise scope_error(CALC_ID, "the second cut is as deep as the teeth.", "Leave less for the second cut.")

    def approach(cut):
        square = cut * ((d - cut) + (d + outside - cut) * math.tan(helix) ** 2)
        return v["clearance"] + math.sqrt(square)

    lead = math.radians(v["hob_lead_angle"])
    swivel = abs(helix - lead) if v["hands"] == "same" else helix + lead
    overrun = v["addendum"] * math.cos(helix) * math.tan(swivel) / math.tan(math.radians(v["pressure_angle"]))
    overrun += v["clearance"]
    stack = v["gears"] * v["face_width"] + v["spacer"] + overrun
    n1 = spindle_speed(v["cutting_speed"], d)
    out = {
        "approach": approach(first),
        "overrun": overrun,
        "travel": stack + approach(first),
        "hob_speed": n1,
        "gear_speed": n1 * k / z,
    }
    time = z * out["travel"] / (n1 * k * v["feed"])
    if two:
        out["finishing_travel"] = stack + approach(v["finishing_depth"])
        out["finishing_hob_speed"] = spindle_speed(v["finishing_speed"], d)
        time += z * out["finishing_travel"] / (out["finishing_hob_speed"] * k * v["finishing_feed"])
    if k > 1 and z % k == 0:
        ctx.warn(
            "common_factor", "The starts of the hob divide the number of teeth: errors of the starts stay on the gear."
        )
    return {**out, "cycle_time": time, "time_per_gear": time / v["gears"]}


register(
    Calculation(
        id=CALC_ID,
        name="Gear hobbing time in one or two cuts",
        version="1.0.0",
        summary="Hobbing time of spur and helical gears from teeth, starts, cutting speed and axial feed, with hob approach, overrun, stacked blanks and a second finishing cut.",
        keywords=(
            "gear hobbing",
            "hobbing time",
            "hob approach",
            "multi-start hob",
            "滚齿",
            "滚齿时间",
            "滚刀",
            "多头滚刀",
        ),
        inputs=(
            Param("teeth", "Number of teeth of the gear.", symbol="z", hard_min=1.0, whole=True, hard_max=10000.0),
            Param(
                "starts",
                "Number of starts of the hob.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="single start",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the gear.",
                unit="mm",
                symbol="d_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_depth", "Whole depth of the teeth.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("addendum", "Addendum of the gear.", unit="mm", symbol="h_a", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="α",
                required=False,
                default=20.0,
                default_reason="standard rack",
                hard_max=45.0,
                hard_min=5.0,
            ),
            Param(
                "helix_angle",
                "Helix angle of the gear; 0 for a spur gear.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="spur gear",
                hard_max=60.0,
                hard_min=0.0,
            ),
            Param(
                "face_width", "Face width of one gear.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "gears",
                "Gears stacked on the arbor.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one gear",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "spacer",
                "Width of all spacers together.",
                unit="mm",
                symbol="b_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "hob_diameter",
                "Outside diameter of the hob.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hob_lead_angle", "Lead angle of the hob.", unit="deg", symbol="γ", hard_max=30.0, hard_min=0.0),
            Param(
                "hands",
                "Hands of gear and hob; without meaning for a spur gear.",
                kind="choice",
                choices=("same", "opposite"),
                required=False,
                default="same",
                default_reason="usual choice",
            ),
            Param(
                "clearance",
                "Clearance added to the approach and again to the overrun.",
                unit="mm",
                symbol="c",
                required=False,
                default=1.0,
                default_reason="source: 0.040 inch",
                hard_min=0.0,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "feed",
                "Axial feed per turn of the gear.",
                unit="mm",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finishing_depth",
                "Depth left for a second cut; without it one cut is made.",
                unit="mm",
                symbol="h_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finishing_speed",
                "Cutting speed of the second cut.",
                unit="m/min",
                symbol="v_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finishing_feed",
                "Axial feed of the second cut per turn of the gear.",
                unit="mm",
                symbol="f_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("approach", "Approach of the first or only cut, with clearance.", "mm", "A_1"),
            Output("overrun", "Overrun, with clearance.", "mm", "U"),
            Output("travel", "Travel of the first or only cut.", "mm", "L_1"),
            Output("hob_speed", "Speed of the hob in the first or only cut.", "rpm", "n_1"),
            Output("gear_speed", "Speed of the gear in the first or only cut.", "rpm", "n_g"),
            Output("finishing_travel", "Travel of the second cut.", "mm", "L_2"),
            Output("finishing_hob_speed", "Speed of the hob in the second cut.", "rpm", "n_2"),
            Output("cycle_time", "Cutting time for the stack.", "min", "t"),
            Output("time_per_gear", "Cutting time for one gear.", "min", "t_g"),
        ),
        formulas=(
            "A = c + √(w·((D + d_a − w)/cos²β − d_a))",
            "w = h (one cut); h − h_2, then h_2 (two cuts)",
            "U = c + h_a·cos β·tan η/tan α, η = |β ∓ γ|",
            "L = N·b + b_s + A + U",
            "n = 1000·v_c/(π·D), n_g = n·k/z",
            "t = Σ z·L/(n·k·f_a), t_g = t/N",
        ),
        assumptions=("The hob is fed along the axis of the gear at a steady rate and starts beside the blank.",),
        limitations=(
            "Loading, radial infeed and shifting of the hob are not included.",
            "With several starts the feed must be lowered; the source takes 0.67 of it for two starts.",
            "The approach for helical gears is the approximation of the source.",
        ),
        sources=(ENDOY,),
        related=(
            "mechanical/M-4001",
            "mechanical/Y-1001",
            "mechanical/Y-2507",
        ),
        formula=_formula,
    )
)
