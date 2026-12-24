"""mechanical/R-5410 — Bridge between two towers on sliding bearings (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5410"
QUAKE_SHARE = {"0.15g": 0.08, "0.20g": 0.10, "0.30g": 0.15, "0.40g": 0.20}  # Table 4.3.15 of JGJ 3


def _formula(v, ctx):
    ends = [v["displacement_1"], v["displacement_2"]]
    warm = v["temperature_change"] * 1.0e-5 * v["span"] * 1000.0 * v["movement_share"]
    slide = ends[0] + ends[1] + warm
    seat = slide + v["bearing_length"] / 2.0 + v["edge_distance"]
    share = QUAKE_SHARE[v["acceleration"]]
    lift = share * v["gravity_load"] * v["span"]
    result = {
        "slide": slide,
        "thermal_movement": warm,
        "seat_length": seat,
        "gap": slide,
        "cross_slide": v["cross_displacement_1"] + v["cross_displacement_2"],
        "vertical_factor": share,
        "vertical_force": lift,
        "largest_reaction": (1.0 + share) * v["gravity_load"] * v["span"] / 2.0,
        "smallest_reaction": (1.0 - share) * v["gravity_load"] * v["span"] / 2.0,
    }
    if v["seat"] is not None:
        result["utilization"] = 100.0 * seat / v["seat"]
        if v["seat"] < seat * (1.0 - 1e-9):
            ctx.warn("seat_too_short", "The bridge can slide off its seat. Make the seat longer.")
    if v["span"] > 12.0:
        ctx.warn(
            "vertical_analysis",
            "Above 12 m of span the vertical earthquake effects should come from a time history or response spectrum analysis, 4.3.14. The force here is then the least value.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bridge between two towers on sliding bearings (JGJ 3)",
        version="1.0.0",
        summary="Room to slide, length of the seat and gap at the ends of a bridge between two tall buildings, and the vertical earthquake force on it, to JGJ 3, 10.5.4 and 4.3.15.",
        keywords=(
            "link bridge",
            "sky bridge",
            "connected towers",
            "sliding bearing",
            "seat length",
            "gap",
            "vertical earthquake",
            "JGJ 3",
            "连体结构",
            "连接体",
            "滑动支座",
            "滑移量",
            "防坠落",
            "竖向地震",
        ),
        inputs=(
            Param(
                "acceleration",
                "Design ground acceleration of the place: 0.15g for intensity 7, 0.20g and 0.30g for 8, 0.40g for 9.",
                kind="choice",
                choices=("0.15g", "0.20g", "0.30g", "0.40g"),
            ),
            positive("span", "Span of the bridge between its bearings.", "m", "L"),
            positive(
                "gravity_load",
                "Gravity load of the bridge in an earthquake: its weight and the part of the live load that counts.",
                "kN/m",
                "g_E",
            ),
            not_negative(
                "displacement_1",
                "Largest movement of tower 1 along the bridge at this height in a rare earthquake.",
                "mm",
                "u_1",
            ),
            not_negative("displacement_2", "The same for tower 2.", "mm", "u_2"),
            Param(
                "cross_displacement_1",
                "Largest movement of tower 1 across the bridge.",
                unit="mm",
                symbol="v_1",
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
            ),
            Param(
                "cross_displacement_2",
                "The same for tower 2.",
                unit="mm",
                symbol="v_2",
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
            ),
            Param(
                "temperature_change",
                "Largest change of temperature of the bridge after it is set.",
                unit="K",
                symbol="ΔT",
                default=30.0,
                default_reason="a rough value for a bridge in the open",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "movement_share",
                "Share of the change of length that goes to this end: 1 when the other end is fixed, 0.5 when both ends slide.",
                unit="1",
                symbol="k_m",
                default=1.0,
                default_reason="the other end is fixed",
                hard_min=0.5,
                hard_max=1.0,
            ),
            positive("bearing_length", "Length of the bearing along the bridge.", "mm", "l_b"),
            Param(
                "edge_distance",
                "Concrete that must stay between the bearing and the edge of the seat.",
                unit="mm",
                symbol="c_e",
                default=100.0,
                default_reason="a usual value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "seat",
                "Length of the seat that is there, from the middle of the bearing at rest to the edge.",
                "mm",
                "l_p",
                False,
            ),
        ),
        outputs=(
            Output("slide", "Movement of the bearing to each side.", "mm", "u"),
            Output("thermal_movement", "Part from the change of temperature.", "mm", "u_T"),
            Output(
                "seat_length",
                "Least length from the middle of the bearing at rest to the edge of the seat.",
                "mm",
                "l_s",
            ),
            Output("gap", "Least gap between the bridge and the tower.", "mm", "w_g"),
            Output("cross_slide", "Movement across the bridge that the bearing and its stops must allow.", "mm", "v"),
            Output("vertical_factor", "Vertical earthquake factor.", "1", "α_v"),
            Output("vertical_force", "Vertical earthquake force on the whole bridge, up or down.", "kN", "F_v"),
            Output(
                "largest_reaction",
                "Largest reaction at one end from gravity and the vertical earthquake.",
                "kN",
                "R_max",
            ),
            Output("smallest_reaction", "Smallest reaction at one end.", "kN", "R_min"),
            Output("utilization", "Needed over given length of the seat.", "percent", "η"),
        ),
        formulas=(
            "u_T = 10⁻⁵·ΔT·L·k_m",
            "u = u_1 + u_2 + u_T, w_g = u, v = v_1 + v_2",
            "l_s = u + l_b/2 + c_e",
            "F_v = α_v·g_E·L, α_v = 0.08 (0.15g), 0.10 (0.20g), 0.15 (0.30g), 0.20 (0.40g)",
            "R_max, R_min = (1 ± α_v)·g_E·L/2",
        ),
        assumptions=(
            "The two towers may move in opposite directions at the same time, so their movements are added.",
            "The bridge is simply supported.",
            "A steel or concrete bridge gets 10⁻⁵ longer for each kelvin.",
        ),
        limitations=(
            SCOPE_WALL,
            "The movements of the towers must come from a time history analysis with a rare earthquake, 10.5.4.",
            "The bridge also needs stops or ropes that keep it from falling and hitting the towers.",
            "For a bridge that is fixed to both towers use a model of the whole building instead.",
        ),
        sources=(
            jgj3("10.5.4, 4.3.14, 4.3.15 and Table 4.3.15", "Sliding bearings and the vertical earthquake."),
            statics,
        ),
        related=(
            "mechanical/R-5411",
            "mechanical/R-8106",
        ),
        formula=_formula,
    )
)
