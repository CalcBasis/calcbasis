"""mechanical/S-1106 — time until a vessel is empty or full."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, positive, segment_area

CALC_ID = "mechanical/S-1106"


def _formula(v, ctx):
    d = v["vessel_diameter"] / 1000.0
    start, end = v["start_level"] / 1000.0, v["end_level"] / 1000.0
    if v["orientation"] == "horizontal":
        if v["shell_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a horizontal vessel needs shell_length.",
                hint="Give the length of the cylindrical shell.",
            )
        if max(start, end) > d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a level is above the top of the vessel.",
                hint="In a horizontal vessel levels count from the lowest point of the shell.",
            )
        length = v["shell_length"] / 1000.0
        change = (segment_area(d, end) - segment_area(d, start)) * length
        surface = 2.0 * math.sqrt(start * (d - start)) * length
    else:
        change = math.pi * d**2 / 4.0 * (end - start)
        surface = math.pi * d**2 / 4.0
    net = v["inflow"] - v["outflow"]
    if change == 0.0 or net * change <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with these flows the level never reaches end_level. No result is returned.",
            hint="The level rises only if the inflow is larger than the outflow. Check the two flows and the two levels.",
        )
    time = change / net * 60.0
    out = {"time": time, "volume": abs(change), "net_flow": net}
    if surface > 0.0:
        out["level_rate"] = net / 60.0 / surface * 1000.0
    if v["reaction_time"] is not None:
        out["spare_time"] = time - v["reaction_time"]
        if time < v["reaction_time"]:
            ctx.warn("too_fast", "The level gets there before anybody can react; raise the volume or trip earlier.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time until a vessel overflows or runs empty after an upset",
        version="1.0.0",
        summary=(
            "Time in which the level moves from one height to another when a pump stops, a control valve sticks "
            "or a feed fails. For upright and lying cylinders with constant flows, compared with the time an "
            "operator needs."
        ),
        keywords=(
            "time to overflow",
            "time to empty vessel pump trip",
            "level rise rate",
            "control valve failure level",
            "high level alarm response time",
            "operator response time",
            "液位上升时间",
            "溢流时间",
            "排空时间",
            "调节阀故障",
            "停泵",
            "报警响应时间",
        ),
        inputs=(
            positive("vessel_diameter", "Inside diameter of the vessel.", "mm", "D"),
            Param(
                "start_level",
                "Level when the upset starts, from the bottom of the shell.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
            ),
            Param(
                "end_level", "Level to watch for: overflow, trip, or the outlet.", unit="mm", symbol="h_2", hard_min=0.0
            ),
            Param("inflow", "Flow into the vessel during the upset.", unit="m**3/h", symbol="Q_in", hard_min=0.0),
            Param("outflow", "Flow out of the vessel during the upset.", unit="m**3/h", symbol="Q_out", hard_min=0.0),
            Param(
                "orientation",
                "Upright cylinder or lying cylinder.",
                kind="choice",
                choices=("vertical", "horizontal"),
                required=False,
                default="vertical",
                default_reason="the more common shape for small vessels",
            ),
            positive("shell_length", "Length of the shell of a horizontal vessel.", "mm", "L", required=False),
            positive("reaction_time", "Time that people or the trip system need.", "min", "t_r", required=False),
        ),
        outputs=(
            Output("time", "Time until the level is reached.", "min", "t"),
            Output("volume", "Volume between the two levels.", "m**3", "V"),
            Output("net_flow", "Inflow minus outflow; negative when the vessel empties.", "m**3/h", "Q_n"),
            Output("level_rate", "Speed of the level at the start; negative when it falls.", "mm/min", "v_h"),
            Output("spare_time", "Time left after the reaction.", "min", "t_s"),
        ),
        formulas=(
            "Q_n = Q_in − Q_out",
            "V = π·D²/4·|h_2 − h_1| (vertical)",
            "V = L·|S(h_2) − S(h_1)| (horizontal)",
            "S(h) = R²·arccos[(R − h)/R] − (R − h)·√(2·R·h − h²), R = D/2",
            "t = V/|Q_n|",
            "v_h = Q_n/A_1, A_1 = surface of the liquid at h_1",
            "t_s = t − t_r",
        ),
        assumptions=(
            ("Both flows stay constant; the liquid keeps its density."),
            ("The heads of the vessel are left out, which is on the safe side for the time."),
        ),
        limitations=(
            ("When the vessel drains by gravity the outflow falls with the level; use mechanical/P-331."),
            ("An outlet starts to draw gas before the level reaches it."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-7001",
            "mechanical/S-1103",
            "mechanical/P-331",
        ),
        formula=_formula,
    )
)
