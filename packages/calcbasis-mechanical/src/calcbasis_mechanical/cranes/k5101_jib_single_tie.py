"""mechanical/K-5101 — tower crane jib on one tie."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5101"


def _formula(v, ctx):
    length, tie, height = v["jib_length"], v["tie_distance"], v["apex_height"]
    if tie > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tie sits beyond the end of the jib.",
            hint="tie_distance must not be larger than jib_length.",
        )
    far = v["trolley_reach"] if v["trolley_reach"] is not None else length
    if far > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley runs beyond the end of the jib.",
            hint="trolley_reach must not be larger than jib_length.",
        )
    weight, load = v["jib_weight"], v["trolley_load"]
    slope = math.atan2(height, tie + v["apex_offset"])
    own = weight * length**2 / 2.0

    def pull(moment: float) -> float:
        return moment / (tie * math.sin(slope))

    largest = pull(own + load * far)
    linear = weight * length - own / tie + load
    square = load / tie + weight / 2.0
    place = min(max(linear / (2.0 * square), 0.0), tie, far) if square > 0.0 else 0.0
    span = place * (linear - square * place)
    over = length - tie
    tip = weight * over**2 / 2.0 + load * max(far - tie, 0.0)
    down = weight * length + load - own / tie
    up = weight * length + load - (own + load * far) / tie
    if up < 0.0:
        ctx.warn(
            "root_lifts", "With the trolley far out the root pin is pushed upward. Design the pin for both senses."
        )
    return {
        "tie_force": largest,
        "tie_force_empty": pull(own),
        "tie_angle": math.degrees(slope),
        "jib_compression": largest * math.cos(slope),
        "span_moment": span,
        "span_position": place,
        "tie_moment": tip,
        "root_down": down,
        "root_up": up,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane jib on one tie: forces and moments",
        version="1.0.0",
        summary="Pull in the tie, compression and largest moments of a horizontal tower crane jib with one tie, for a trolley at its worst places.",
        keywords=(
            "tower crane jib tie force",
            "saddle jib single tie",
            "hammerhead crane jib moment",
            "jib pendant bar force",
            "起重臂 单吊点",
            "塔吊 起重臂 拉杆",
            "水平臂 弯矩 小车",
        ),
        inputs=(
            positive("jib_length", "From the root pin to the end of the jib.", "m", "L"),
            positive("tie_distance", "From the root pin to the tie.", "m", "l_t"),
            positive("apex_height", "Height of the upper end of the tie above the axis of the jib.", "m", "h"),
            optional_zero(
                "apex_offset", "Upper end of the tie behind the root pin.", "m", "e", "straight above the pin"
            ),
            optional_zero("jib_weight", "Weight of the jib per metre.", "kN/m", "q", "not counted"),
            positive("trolley_load", "Load with its dynamic factor, plus trolley and hook block.", "kN", "P"),
            positive(
                "trolley_reach",
                "Largest distance of the trolley with this load from the root pin. Empty: to the end of the jib.",
                "m",
                "x_max",
                required=False,
            ),
        ),
        outputs=(
            Output("tie_force", "Largest pull in the tie, with the trolley far out.", "kN", "T"),
            Output("tie_force_empty", "Pull in the tie from the jib alone.", "kN", "T_0"),
            Output("tie_angle", "Angle between tie and jib.", "deg", "α"),
            Output("jib_compression", "Compression of the jib between root and tie, with this pull.", "kN", "N"),
            Output("span_moment", "Largest moment between root and tie, bottom in tension.", "kN*m", "M_f"),
            Output("span_position", "Place of the trolley for this moment.", "m", "x_f"),
            Output("tie_moment", "Largest moment at the tie, top in tension.", "kN*m", "M_t"),
            Output("root_down", "Force of the root on its pin with the trolley at the mast, down.", "kN", "V_1"),
            Output("root_up", "The same with the trolley far out. Negative: up.", "kN", "V_2"),
        ),
        formulas=(
            "α = arctan(h/(l_t + e))",
            "T = (q·L²/2 + P·x_max)/(l_t·sin α), T_0 = q·L²/(2·l_t·sin α), N = T·cos α",
            "M(x) = x·(q·L − q·L²/(2·l_t) + P) − x²·(P/l_t + q/2), M_f = max M(x) = M(x_f) for x ≤ l_t",
            "M_t = q·(L − l_t)²/2 + P·(x_max − l_t)",
            "V_1 = q·L + P − q·L²/(2·l_t), V_2 = V_1 − P·x_max/l_t",
        ),
        assumptions=(
            "The jib turns freely at its root pin and at the tie, and the tie meets the axis of the jib.",
            "The weight of the jib is spread evenly.",
        ),
        limitations=(
            "Only for one tie. A jib with two ties shares its load by the stretch of the ties.",
            "Compression and span moment belong to different places of the trolley. Taking both together is on the safe side.",
            "The effect of the compression on the bent jib, side forces, wind and the weight of the tie are left out.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5103", "mechanical/K-5108", "mechanical/K-1205"),
        formula=_formula,
    )
)
