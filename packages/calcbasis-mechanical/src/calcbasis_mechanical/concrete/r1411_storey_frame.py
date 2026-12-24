"""mechanical/R-1411 — Moments of one storey of a frame under floor load."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)
from ._floor_frame import floor_frame, largest_sag

CALC_ID = "mechanical/R-1411"


def _formula(v, ctx):
    spans = [v["span_1"]]
    loads = [v["load_1"]]
    for number in (2, 3):
        span, load = v[f"span_{number}"], v[f"load_{number}"]
        if (span is None) != (load is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: span {number} needs its length and its load.",
                hint="Give both, or leave both out.",
            )
        if span is not None:
            if len(spans) < number - 1:
                raise CalcError(
                    "missing_input", f"{CALC_ID}: span_3 needs span_2.", hint="Fill the spans from the left."
                )
            spans.append(span)
            loads.append(load)
    low = 4.0 * v["column_inertia"] / v["lower_height"]
    up = 0.0
    if v["upper_height"] is not None:
        up = 4.0 * v["upper_factor"] * v["column_inertia"] / v["upper_height"]
    beams = [v["beam_inertia"] / span for span in spans]
    ends, turn = floor_frame(spans, loads, beams, [low + up] * (len(spans) + 1))
    result = {"moment_a": ends[0][0], "moment_b_left": ends[0][1]}
    names = (("moment_b_right", "moment_c_left"), ("moment_c_right", "moment_d"))
    for (left, right), (m1, m2) in zip(names, ends[1:], strict=False):
        result[left], result[right] = m1, m2
    for number, (span, load, (m1, m2)) in enumerate(zip(spans, loads, ends, strict=True), 1):
        result[f"span_moment_{number}"] = largest_sag(span, load, m1, m2)
        if load > 0.0 and largest_sag(span, load, m1, m2) < 0.0:
            ctx.warn("hogging_span", f"Span {number} has tension at the top over its whole length.")
    for joint, place in ((0, "edge"), (1, "inner")):
        result[f"{place}_column_below"] = low * turn[joint]
        if up > 0.0:
            result[f"{place}_column_above"] = up * turn[joint]
    result["first_shear"] = loads[0] * spans[0] / 2.0 + (ends[0][0] - ends[0][1]) / spans[0]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of one storey of a frame under floor load",
        version="1.0.0",
        summary="Moments at the ends and within the spans of the beams of one frame storey, and moments of the columns, under even floor loads, with the columns fixed at their far ends.",
        keywords=(
            "storey by storey method",
            "layer method",
            "substitute frame",
            "moment distribution",
            "frame moments",
            "floor load",
            "分层法",
            "弯矩分配法",
            "框架内力",
            "竖向荷载",
            "楼层框架",
        ),
        inputs=(
            positive("span_1", "Length of the first span, from axis to axis.", "m", "l_1"),
            not_negative("load_1", "Even load on the first span.", "kN/m", "q_1"),
            positive("span_2", "Length of the second span.", "m", "l_2", False),
            not_negative("load_2", "Even load on the second span.", "kN/m", "q_2", False),
            positive("span_3", "Length of the third span.", "m", "l_3", False),
            not_negative("load_3", "Even load on the third span.", "kN/m", "q_3", False),
            positive("beam_inertia", "Second moment of area of the beams, the same in all spans.", "mm**4", "I_b"),
            positive(
                "column_inertia", "Second moment of area of each column, the same above and below.", "mm**4", "I_c"
            ),
            positive("lower_height", "Height of the storey below the beams.", "m", "h_1"),
            positive("upper_height", "Height of the storey above. Leave it out for the roof.", "m", "h_2", False),
            Param(
                "upper_factor",
                "Factor on the stiffness of the upper columns. Below 1 it allows for far ends that turn.",
                unit="1",
                symbol="k_u",
                default=1.0,
                default_reason="far ends fully fixed",
                hard_min=0.1,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment_a", "Moment at the first column, tension at the top.", "kN*m", "M_A"),
            Output("moment_b_left", "Moment at the second column, end of the first span.", "kN*m", "M_Bl"),
            Output("moment_b_right", "Moment at the second column, start of the second span.", "kN*m", "M_Br"),
            Output("moment_c_left", "Moment at the third column, end of the second span.", "kN*m", "M_Cl"),
            Output("moment_c_right", "Moment at the third column, start of the third span.", "kN*m", "M_Cr"),
            Output("moment_d", "Moment at the fourth column.", "kN*m", "M_D"),
            Output("span_moment_1", "Largest moment within the first span, tension at the bottom.", "kN*m", "M_1"),
            Output("span_moment_2", "The same for the second span.", "kN*m", "M_2"),
            Output("span_moment_3", "The same for the third span.", "kN*m", "M_3"),
            Output("edge_column_below", "Moment at the top of the first column below the beams.", "kN*m", "M_e1"),
            Output("edge_column_above", "Moment at the foot of the first column above.", "kN*m", "M_e2"),
            Output("inner_column_below", "Moment at the top of the second column below.", "kN*m", "M_i1"),
            Output("inner_column_above", "Moment at the foot of the second column above.", "kN*m", "M_i2"),
            Output("first_shear", "Shear force of the first span at the first column.", "kN", "V_A"),
        ),
        formulas=(
            "k_b = I_b/l, S = 4·I_c/h_1 + 4·k_u·I_c/h_2",
            "Each joint: S·φ + Σ(4·k_b·φ + 2·k_b·φ_n) = q·l²/12 on the right − q·l²/12 on the left",
            "M_l = q·l²/12 − k_b·(4·φ_l + 2·φ_r), M_r = q·l²/12 + k_b·(2·φ_l + 4·φ_r)",
            "M_s = R·x − q·x²/2 − M_l, R = q·l/2 + (M_l − M_r)/l, x = R/q",
            "M_e1 = 4·I_c/h_1·φ_A, M_e2 = 4·k_u·I_c/h_2·φ_A",
        ),
        assumptions=(
            "The columns are fixed at their far ends, and the floor does not move sideways.",
            "All members have the same elastic modulus and do not change along their length.",
            "This solves the joints at once. Moment distribution by hand comes to the same moments after enough rounds.",
        ),
        limitations=(
            "Only for floor loads. Wind and earthquake need the whole frame.",
            "A real far end turns a little. Some textbooks therefore lower the stiffness of upper columns, which upper_factor allows.",
            "The column moments of two storeys next to each other add up where both floors carry load.",
            "Frames that are clearly not symmetric also sway under floor load. This is left out.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-1407",
            "mechanical/R-1410",
            "mechanical/R-1413",
            "mechanical/R-1409",
        ),
        formula=_formula,
    )
)
