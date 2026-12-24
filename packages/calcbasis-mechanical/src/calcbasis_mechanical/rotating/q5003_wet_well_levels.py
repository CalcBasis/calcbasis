"""mechanical/Q-5003 — start and stop levels of the pumps in a wet well."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CYCLES

CALC_ID = "mechanical/Q-5003"


def _formula(v, ctx):
    area, step = v["plan_area"], v["level_step"]
    flows = [v["flow_one"]]
    if v["flow_two"] is not None:
        flows.append(v["flow_two"])
    if v["flow_three"] is not None:
        if v["flow_two"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: flow_three needs flow_two.", hint="Give the flow with two pumps."
            )
        flows.append(v["flow_three"])
    if any(b <= a for a, b in zip(flows, flows[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: each further pump must raise the flow.",
            hint="Give the flow of all pumps together.",
        )
    out = {}
    start, before = None, 0.0
    for k, (name, flow) in enumerate(zip(("one", "two", "three"), flows, strict=False)):
        stop = v["stop_level"] + k * step
        volume = (flow - before) / (4.0 * v["starts_per_hour"])
        level = stop + max(volume / area, step)
        if start is not None:
            level = max(level, start + step)
        out[f"start_{name}"] = level
        if k:
            out[f"stop_{name}"] = stop
        else:
            out["volume_one"] = area * (level - stop)
        start, before = level, flow
    alarm = start + step
    out["alarm_level"] = alarm
    if v["overflow_level"] is not None:
        free = v["overflow_level"] - alarm
        out["freeboard"] = free
        if free < 0.0:
            ctx.warn("overflow_first", f"The well overflows {-free:.3g} m below the alarm level. Use a larger area.")
        elif v["inflow"] is not None:
            out["time_to_overflow"] = 60.0 * area * free / v["inflow"]
    elif v["inflow"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the time needs overflow_level.", hint="Give the level of the overflow."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Start and stop levels of the pumps in a wet well",
        version="1.0.0",
        summary="Start and stop levels for up to three pumps that switch on one after the other, from the flow with one, two and three pumps running, the allowed starts and the area of the well, with the alarm level and the time left until it overflows.",
        keywords=(
            "pump start level",
            "pump stop level",
            "wet well levels",
            "lead lag pump",
            "high level alarm",
            "起泵液位",
            "停泵液位",
            "液位设定",
            "集水池",
            "高液位报警",
        ),
        inputs=(
            Param(
                "plan_area", "Free area of the well.", unit="m**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("stop_level", "Stop level of the first pump, above the least submergence.", unit="m", symbol="z_0"),
            Param(
                "flow_one",
                "Flow with one pump running.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_two",
                "Flow with two pumps running.",
                unit="m**3/h",
                symbol="Q_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_three",
                "Flow with three pumps running.",
                unit="m**3/h",
                symbol="Q_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starts_per_hour",
                "Allowed starts per hour of each pump.",
                unit="1/hour",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "level_step",
                "Least distance between two switching levels.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("overflow_level", "Level at which the well overflows.", unit="m", symbol="z_f", required=False),
            Param(
                "inflow",
                "Largest inflow, for the time to overflow with all pumps off.",
                unit="m**3/h",
                symbol="Q_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("start_one", "Start level of the first pump.", "m", "z_1"),
            Output("stop_two", "Stop level of the second pump.", "m", "z_s2"),
            Output("start_two", "Start level of the second pump.", "m", "z_2"),
            Output("stop_three", "Stop level of the third pump.", "m", "z_s3"),
            Output("start_three", "Start level of the third pump.", "m", "z_3"),
            Output("alarm_level", "High level alarm, one step above the last start.", "m", "z_a"),
            Output("volume_one", "Volume between start and stop of the first pump.", "m**3", "V_1"),
            Output("freeboard", "Overflow level less alarm level.", "m", "h_f"),
            Output("time_to_overflow", "Time from the alarm to the overflow with all pumps off.", "min", "t_f"),
        ),
        formulas=(
            "V_k = (Q_k − Q_(k−1))/(4·Z)",
            "z_1 = z_0 + max(V_1/A; h_s)",
            "z_sk = z_0 + (k − 1)·h_s, z_k = max(z_sk + V_k/A; z_(k−1) + h_s)",
            "z_a = z_last + h_s, t_f = 60·A·(z_f − z_a)/Q_i",
        ),
        assumptions=(
            "The pumps start one after the other at rising levels and stop in the reverse order.",
            "A further pump switches most often when the inflow lies half way between the two flows.",
        ),
        limitations=(
            "When the pumps change places after each cycle they start less often, so the levels are on the safe side.",
            "Float switches need a larger step than a level transmitter.",
            "The least level above the suction mouth is in mechanical/P-346.",
        ),
        sources=(CYCLES,),
        related=(
            "mechanical/Q-5001",
            "mechanical/P-346",
            "mechanical/P-342",
        ),
        formula=_formula,
    )
)
