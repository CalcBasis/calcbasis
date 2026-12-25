"""mechanical/Q-5005 — storage of a pump station during a storm."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STORAGE, scope_error

CALC_ID = "mechanical/Q-5005"


MOST_EVENTS = 20000


def _first(volume, rate, slope, target, limit):
    """First time after 0 and up to limit at which volume + rate·t + slope·t²/2 reaches target, else None."""
    a, c = 0.5 * slope, volume - target
    if abs(a) * limit < 1e-13 * abs(rate) or a == 0.0:
        roots = [-c / rate] if rate else []
    else:
        root = rate**2 - 4.0 * a * c
        if root < 0.0:
            return None
        q = -0.5 * (rate + math.copysign(math.sqrt(root), rate))
        roots = [q / a] + ([c / q] if q else [])
    return min((t for t in roots if 1e-12 < t <= limit), default=None)


def _formula(v, ctx):
    points, pumps, capacity = v["inflow"], v["pumps"], v["capacity"]
    times = [p["time"] / 60.0 for p in points]
    if any(b <= a for a, b in pairwise(times)):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the times of the inflow must rise.", hint="Sort the rows of inflow."
        )
    for p in pumps:
        if p["stop_volume"] >= p["start_volume"]:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a pump must stop at a smaller volume than it starts.", hint="Check pumps."
            )
        if capacity is not None and p["start_volume"] > capacity:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a pump starts above the capacity, so it never runs.", hint="Check pumps."
            )
    volume = v["initial_volume"]
    if capacity is not None and volume > capacity:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the initial volume exceeds the capacity.", hint="Check initial_volume."
        )
    running = [volume >= p["start_volume"] for p in pumps]
    starts, events = sum(running), 0
    peak, peak_time = volume, times[0]
    pumped = spilled = largest = 0.0
    for (t0, t1), (a, b) in zip(pairwise(times), pairwise(points), strict=True):
        slope, now = (b["flow"] - a["flow"]) / (t1 - t0), 0.0
        length = t1 - t0
        while now < length:
            events += 1
            if events > MOST_EVENTS:
                raise scope_error(
                    CALC_ID, "the pumps switch too often to follow.", "Raise the volume between start and stop."
                )
            out = sum(p["flow"] for p, on in zip(pumps, running, strict=True) if on)
            largest = max(largest, out)
            rate, left = a["flow"] + slope * now - out, length - now
            full = capacity is not None and volume >= capacity * (1.0 - 1e-12)
            if full and (rate > 0.0 or (rate == 0.0 and slope > 0.0)):
                # the storage stays full while more comes in than goes out
                step = min(left, -rate / slope) if slope < 0.0 else left
                spilled += rate * step + 0.5 * slope * step**2
                pumped += out * step
                now = length if step >= left else now + step
                continue
            targets = [
                ("stop" if on else "start", i, p["stop_volume" if on else "start_volume"])
                for i, (p, on) in enumerate(zip(pumps, running, strict=True))
            ]
            if capacity is not None and not full:
                targets.append(("full", -1, capacity))
            step, hits = left, []
            for kind, i, target in targets:
                t = _first(volume, rate, slope, target, left)
                if t is None:
                    continue
                if t < step - 1e-12:
                    step, hits = t, [(kind, i, target)]
                elif t <= step + 1e-12:
                    hits.append((kind, i, target))
            top = -rate / slope if slope < 0.0 and rate > 0.0 else None
            if top is not None and top < step:
                crest = volume + 0.5 * rate * top
                if crest > peak:
                    peak, peak_time = crest, t0 + now + top
            volume += rate * step + 0.5 * slope * step**2
            pumped += out * step
            now = length if step >= left else now + step
            for kind, i, target in hits:
                volume = target
                if kind != "full":
                    running[i] = kind == "start"
                    starts += kind == "start"
            volume = max(volume, 0.0)
            if volume > peak:
                peak, peak_time = volume, t0 + now
    came = sum(
        0.5 * (a["flow"] + b["flow"]) * (t1 - t0)
        for (t0, t1), (a, b) in zip(pairwise(times), pairwise(points), strict=True)
    )
    if spilled > 0.0:
        ctx.warn("overflow", "The storage fills and water spills: add storage or pump capacity.")
    if volume > max(p["start_volume"] for p in pumps):
        ctx.warn(
            "still_filling",
            "Water is still above the last start level at the end: extend the inflow until the storage is empty.",
        )
    result = {
        "peak_volume": peak,
        "peak_time": 60.0 * peak_time,
        "peak_inflow": max(p["flow"] for p in points),
        "peak_pumped": largest,
        "inflow_volume": came,
        "pumped_volume": pumped,
        "spilled_volume": spilled,
        "final_volume": volume,
        "starts": starts,
    }
    if capacity is not None:
        result["free_volume"] = capacity - peak
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storage of a pump station during a storm",
        version="1.0.0",
        summary="Water stored in front of a pump station while the inflow rises and falls, with pumps that start and stop at set volumes: the largest volume and its time, the overflow, the pumped volume and the number of starts.",
        keywords=(
            "storage routing",
            "inflow hydrograph",
            "storm water pump station",
            "detention",
            "wet well storage",
            "overflow",
            "调蓄",
            "雨水泵站",
            "来水过程线",
            "溢流",
            "调蓄池",
        ),
        inputs=(
            Param(
                "inflow",
                "Points of the inflow in the order of rising time; the flow between them changes evenly.",
                kind="table",
                fields=(
                    Param("time", "Time from the start.", unit="min", hard_min=0.0),
                    Param("flow", "Inflow at that time.", unit="m**3/h", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=60,
            ),
            Param(
                "pumps",
                "One row for each pump.",
                kind="table",
                fields=(
                    Param("flow", "Flow of the pump.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "start_volume",
                        "Stored volume at which it starts.",
                        unit="m**3",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("stop_volume", "Stored volume at which it stops.", unit="m**3", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=10,
            ),
            Param(
                "capacity",
                "Volume that can be stored before water spills.",
                unit="m**3",
                symbol="V_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_volume",
                "Volume at the start.",
                unit="m**3",
                symbol="V_0",
                required=False,
                default=0.0,
                default_reason="empty storage",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("peak_volume", "Largest stored volume.", "m**3", "V_p"),
            Output("peak_time", "Time at which it is reached first.", "min", "t_p"),
            Output("peak_inflow", "Largest inflow.", "m**3/h", "Q_p"),
            Output("peak_pumped", "Largest pumped flow.", "m**3/h", "Q_o"),
            Output("inflow_volume", "Water that came in.", "m**3", "V_in"),
            Output("pumped_volume", "Water that was pumped.", "m**3", "V_out"),
            Output("spilled_volume", "Water that spilled.", "m**3", "V_s"),
            Output("final_volume", "Volume at the last point.", "m**3", "V_e"),
            Output("starts", "Starts of all pumps together.", "1", "z"),
            Output("free_volume", "Capacity that stays free at the peak.", "m**3", "V_f"),
        ),
        formulas=(
            "dV/dt = Q_in(t) − ΣQ_i",
            "pump i starts at V = V_1i and stops at V = V_2i",
            "V_e = V_0 + V_in − V_out − V_s",
        ),
        assumptions=(
            "Each pump gives a constant flow while it runs and reaches it at once.",
            "The volume stored in the pipes in front of the station counts as part of the storage.",
        ),
        limitations=(
            "The inflow must be known: it is not worked out from rain here.",
            "The head, and so the flow of the pumps, does not change with the level.",
            "A pump that is out of service is left out by leaving out its row.",
        ),
        sources=(STORAGE,),
        related=(
            "mechanical/Q-5001",
            "mechanical/Q-5003",
            "mechanical/S-7001",
        ),
        formula=_formula,
    )
)
