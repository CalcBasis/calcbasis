"""mechanical/S-7001 — surge volume from a flow schedule."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, share

CALC_ID = "mechanical/S-7001"


def _formula(v, ctx):
    total = highest = lowest = 0.0
    inflow = time = 0.0
    for row in v["schedule"]:
        change = (row["inflow"] - row["outflow"]) / 60.0 * row["duration"]
        total += change
        highest, lowest = max(highest, total), min(lowest, total)
        inflow += row["inflow"] / 60.0 * row["duration"]
        time += row["duration"]
    working = highest - lowest
    if abs(total) > 1e-6 * max(inflow, working, 1e-12):
        ctx.warn("not_balanced", "The schedule does not end at the volume it started with; repeated, it drifts.")
    out = {
        "working_volume": working,
        "vessel_volume": working / v["working_share"],
        "start_volume": -lowest,
        "net_change": total,
        "schedule_time": time,
    }
    if inflow > 0.0:
        out["surge_time"] = working / (inflow / time)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surge drum volume from a flow schedule",
        version="1.0.0",
        summary=(
            "Volume that a surge or buffer vessel needs so that it neither overflows nor runs empty while inflow "
            "and outflow differ. The schedule lists periods with their flows; one row is enough for a single "
            "upset."
        ),
        keywords=(
            "surge drum volume",
            "buffer tank volume",
            "surge capacity",
            "equalization tank",
            "flow fluctuation",
            "batch to continuous",
            "缓冲罐容积",
            "调节池容积",
            "进出流量波动",
            "缓冲容量",
            "中间罐",
        ),
        inputs=(
            Param(
                "schedule",
                "Periods in order, each with its duration and the flows in and out.",
                kind="table",
                fields=(
                    Param(
                        "duration",
                        "Length of the period.",
                        unit="min",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("inflow", "Flow into the vessel.", unit="m**3/h", symbol="Q_in", hard_min=0.0),
                    Param("outflow", "Flow out of the vessel.", unit="m**3/h", symbol="Q_out", hard_min=0.0),
                ),
                max_rows=100,
            ),
            share(
                "working_share",
                "Share of the vessel between the low and the high level.",
                "x_w",
                required=False,
                default=0.6,
                default_reason="room for the alarms and trips below and above",
            ),
        ),
        outputs=(
            Output("working_volume", "Volume between the low and the high level.", "m**3", "V_w"),
            Output("vessel_volume", "Volume of the whole vessel.", "m**3", "V"),
            Output("start_volume", "Working volume that must be there at the start.", "m**3", "V_0"),
            Output("net_change", "Change of the contents over the whole schedule.", "m**3", "ΔV"),
            Output("schedule_time", "Length of the schedule.", "min", "t_s"),
            Output("surge_time", "Working volume over the mean inflow.", "min", "t_w"),
        ),
        formulas=(
            "V_i = V_{i−1} + (Q_in − Q_out)·t_i, V before the first period = 0",
            "V_w = max V_i − min V_i, with the start counted",
            "V = V_w/x_w, V_0 = −min V_i",
            "ΔV = V_n, t_s = Σ t_i",
            "t_w = V_w·t_s/Σ(Q_in·t_i)",
        ),
        assumptions=(("The flows are constant within each period; the density does not change."),),
        limitations=(
            ("The time an operator or a standby pump needs to react must be in the schedule."),
            ("The volume is for liquid; a surge vessel for gas follows from the pressure swing (mechanical/F-9303)."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-1103",
            "mechanical/P-331",
            "mechanical/F-7002",
        ),
        formula=_formula,
    )
)
