"""mechanical/F-8106 — two cylinders in series that move together."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import NPTEL, pressure
from ._oil import positive

CALC_ID = "mechanical/F-8106"

NPTEL_SERIES = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lectures 24 and 25",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="1.11.2 Cylinders connected in series; Example 1.7",
    url=NPTEL + "Module%203/Lecture%2025.pdf",
    note="Read for the balance of the two pistons and Example 1.7: two loads of 22,000 N on 65 cm² and 50 cm² need "
    "6.77 MPa, and 6.93 MPa with 300 kPa in the return line.",
)


def _circle(d: float) -> float:
    return math.pi * d**2 / 400.0


def _formula(v, ctx):
    a1, a2 = _circle(v["bore_1"]), _circle(v["bore_2"])
    ring1, ring2 = a1 - _circle(v["rod_1"]), a2 - _circle(v["rod_2"])
    between = (100.0 * v["load_2"] + v["return_pressure"] * ring2) / a2
    pump = (100.0 * v["load_1"] + between * ring1) / a1
    ratio = ring1 / a2
    out = {
        "pump_pressure": pump,
        "middle_pressure": between,
        "speed_ratio": ratio,
        "matching_bore_2": 20.0 * math.sqrt(ring1 / math.pi),
        "rod_annulus_1": ring1,
    }
    if v["flow"] is not None:
        out["speed_1"] = v["flow"] / (6.0 * a1)
        out["speed_2"] = out["speed_1"] * ratio
    if v["stroke"] is not None:
        out["position_error"] = v["stroke"] * (ratio - 1.0)
    if abs(ratio - 1.0) > 0.01:
        ctx.warn(
            "not_synchronous",
            f"The second cylinder moves {ratio:.3f} times as fast as the first. For the same speed its bore must be "
            f"{out['matching_bore_2']:.4g} mm.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two hydraulic cylinders in series: pressures and synchronous speed",
        version="1.0.0",
        summary=(
            "Pump pressure and pressure between two cylinders in series, where the oil from the rod side of the first "
            "drives the second, the speeds of both, and the bore that makes them move together."
        ),
        keywords=(
            "cylinders in series",
            "synchronous cylinders",
            "synchronisation",
            "tandem connection",
            "same speed",
            "master slave cylinder",
            "串联油缸",
            "同步回路",
            "同步误差",
            "串联缸同步",
            "两缸同步",
        ),
        inputs=(
            Param("load_1", "Load of the first cylinder, against extending.", unit="kN", symbol="F_1", hard_min=0.0),
            Param("load_2", "Load of the second cylinder, against extending.", unit="kN", symbol="F_2", hard_min=0.0),
            positive("bore_1", "Bore of the first cylinder.", "mm", "D_1"),
            Param("rod_1", "Rod diameter of the first cylinder.", unit="mm", symbol="d_1", hard_min=0.0),
            positive("bore_2", "Bore of the second cylinder.", "mm", "D_2"),
            Param("rod_2", "Rod diameter of the second cylinder.", unit="mm", symbol="d_2", hard_min=0.0),
            pressure(
                "return_pressure",
                "Pressure on the rod side of the second cylinder.",
                "p_3",
                required=False,
                default=0.0,
                default_reason="return line without loss",
            ),
            positive("flow", "Flow to the first cylinder.", "L/min", "Q", required=False),
            positive("stroke", "Stroke of the first cylinder, for the position error.", "mm", "s", required=False),
        ),
        checks=(
            Check(
                "rods_smaller_than_bores",
                "hard",
                "Each rod must be smaller than its bore.",
                lambda v: v["rod_1"] < v["bore_1"] and v["rod_2"] < v["bore_2"],
                hint="Check that bore and rod diameter were not swapped.",
            ),
        ),
        outputs=(
            Output("pump_pressure", "Pressure at the first cylinder.", "bar", "p_1"),
            Output("middle_pressure", "Pressure between the two cylinders.", "bar", "p_2"),
            Output("speed_ratio", "Speed of the second cylinder over that of the first.", "1", "r_v"),
            Output("matching_bore_2", "Bore of the second cylinder for the same speed.", "mm", "D_2s"),
            Output("speed_1", "Speed of the first cylinder.", "m/s", "v_1"),
            Output("speed_2", "Speed of the second cylinder.", "m/s", "v_2"),
            Output("position_error", "Lead of the second cylinder at the end of the stroke.", "mm", "Δs"),
            Output("rod_annulus_1", "Rod side area of the first cylinder.", "cm**2", "A_r1", intermediate=True),
        ),
        formulas=(
            "A_1 = π·D_1²/4, A_2 = π·D_2²/4",
            "A_r1 = A_1 − π·d_1²/4, A_r2 = A_2 − π·d_2²/4",
            "p_2 = (F_2 + p_3·A_r2)/A_2",
            "p_1 = (F_1 + p_2·A_r1)/A_1",
            "r_v = A_r1/A_2, v_1 = Q/A_1, v_2 = r_v·v_1",
            "D_2s = √(D_1² − d_1²)",
            "Δs = s·(r_v − 1)",
        ),
        assumptions=("Both cylinders extend; no leakage; friction is part of the loads.",),
        limitations=(
            "Leakage adds up from stroke to stroke: the circuit needs a way to refill or drain the middle line.",
            "The middle line can see a higher pressure than the pump when the first cylinder is pushed by its load.",
        ),
        sources=(NPTEL_SERIES,),
        related=("mechanical/F-3002", "mechanical/F-3003", "mechanical/F-4110"),
        formula=_formula,
    )
)
