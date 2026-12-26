"""mechanical/Z-5401 — throughput, gap and speed of unit loads."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SPACING, scope_error

CALC_ID = "mechanical/Z-5401"


def _formula(v, ctx):
    names = ("flow", "gap", "speed")
    given = [n for n in names if v[n] is not None]
    if len(given) != 2:
        code = "missing_input" if len(given) < 2 else "invalid_value"
        raise CalcError(code, f"{CALC_ID}: give two of flow, gap and speed.", hint="The third follows from them.")
    length, flow, gap, speed = v["load_length"] / 1000.0, v["flow"], v["gap"], v["speed"]
    if gap is None:
        pitch = 3600.0 * speed / flow
        if pitch < length * (1.0 - 1e-9):
            raise scope_error(CALC_ID, "at this speed the loads would overlap.", "Raise the speed or split the flow.")
        gap = max(0.0, 1000.0 * (pitch - length))
    pitch = length + gap / 1000.0
    if speed is None:
        speed = flow * pitch / 3600.0
    out = {
        "throughput": 3600.0 * speed / pitch,
        "load_gap": gap,
        "belt_speed": speed,
        "pitch": 1000.0 * pitch,
        "cycle_time": pitch / speed,
        "cover": length / pitch,
    }
    if v["load_mass"] is not None:
        out["line_load"] = v["load_mass"] / pitch
    if v["length"] is not None:
        out["loads_on_conveyor"] = v["length"] / pitch
        out["transit_time"] = v["length"] / speed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Throughput, gap and speed of unit loads",
        version="1.0.0",
        summary="Loads per hour, gap between them or belt speed, whichever two of them are given, with the share of the belt that is covered and the mass per metre.",
        keywords=(
            "cartons per hour",
            "conveyor throughput",
            "gap between boxes",
            "unit load spacing",
            "conveyor speed",
            "件货流量",
            "每小时件数",
            "件距",
            "输送速度",
            "箱子间隔",
        ),
        inputs=(
            Param(
                "load_length",
                "Length of a load along the conveyor.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Loads per hour. Give two of flow, gap and speed.",
                unit="1/hour",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("gap", "Gap between two loads.", unit="mm", symbol="s", required=False, hard_min=0.0),
            Param(
                "speed",
                "Speed of the conveyor.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_mass",
                "Mass of one load, for the mass per metre.",
                unit="kg",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the conveyor, for the loads on it.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("throughput", "Loads per hour.", "1/hour", "q_u"),
            Output("load_gap", "Gap between two loads.", "mm", "s_u"),
            Output("belt_speed", "Speed.", "m/s", "v_u"),
            Output("pitch", "Distance from front edge to front edge.", "mm", "p"),
            Output("cycle_time", "Time from one load to the next.", "s", "T"),
            Output("cover", "Share of the length that is covered.", "1", "φ"),
            Output("line_load", "Mean mass per metre.", "kg/m", "m_G"),
            Output("loads_on_conveyor", "Mean number of loads on the conveyor.", "1", "N"),
            Output("transit_time", "Time for the length.", "s", "t_L"),
        ),
        formulas=(
            "p = l + s_u, q_u = 3600·v_u/p",
            "T = p/v_u, φ = l/p, m_G = m/p",
            "N = L/p, t_L = L/v_u",
        ),
        assumptions=("All loads have the same length and gap.",),
        limitations=(
            "Real flows come in bursts: size for the peak, not for the mean of a day.",
            "Scanners, sorters and merges need a least gap of their own.",
        ),
        sources=(SPACING,),
        related=(
            "mechanical/Z-5402",
            "mechanical/Z-5404",
            "mechanical/Z-5405",
            "mechanical/Z-5406",
        ),
        formula=_formula,
    )
)
