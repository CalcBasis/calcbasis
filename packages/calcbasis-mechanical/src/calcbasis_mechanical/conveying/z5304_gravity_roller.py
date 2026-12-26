"""mechanical/Z-5304 — speed of a load on a gravity roller conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROLLER_CODE, ROLLER_RUN, G, scope_error

CALC_ID = "mechanical/Z-5304"


def _formula(v, ctx):
    slope = math.radians(v["slope"])
    pull = G * (math.sin(slope) - v["resistance"] * math.cos(slope))
    if pull <= 1e-9 * G:
        raise scope_error(CALC_ID, "friction holds the load on this slope.", "Make the slope steeper or use a drive.")
    mass, pitch, start = v["load_mass"], v["pitch"] / 1000.0, v["start_speed"]
    final = math.sqrt(pull * mass * pitch / v["roller_rim_mass"])
    decay = 2.0 * v["roller_rim_mass"] * v["length"] / (mass * pitch)
    # speed gained, written so that short and heavy cases keep their digits
    end = math.sqrt(start**2 * math.exp(-decay) - final**2 * math.expm1(-decay))
    time = final / (2.0 * pull) * (2.0 * math.log1p((end - start) / (final + start)) + decay)
    return {
        "least_slope": math.degrees(math.atan(v["resistance"])),
        "final_speed": final,
        "end_speed": end,
        "travel_time": time,
        "start_acceleration": pull,
        "end_energy": mass * end**2 / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Speed of a load on a gravity roller conveyor",
        version="1.0.0",
        summary="Least slope, final speed, speed and time over a given length for a load that rolls down a gravity roller conveyor and has to start every roller.",
        keywords=(
            "gravity roller conveyor",
            "roller conveyor slope",
            "terminal speed",
            "unpowered roller",
            "load runs too fast",
            "重力辊道",
            "无动力辊道",
            "辊道坡度",
            "件货末端速度",
            "滑行",
        ),
        inputs=(
            Param("load_mass", "Mass of the load.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slope",
                "Slope of the conveyor.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "resistance",
                "Rolling resistance: friction force over weight, from rolling and bearings.",
                symbol="f",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "roller_rim_mass",
                "Moment of inertia of one roller over the square of its radius; for a thin tube almost its mass.",
                unit="kg",
                symbol="m_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pitch", "Pitch of the rollers.", unit="mm", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length of the slope.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "start_speed",
                "Speed at the upper end.",
                unit="m/s",
                symbol="v_0",
                required=False,
                default=0.0,
                default_reason="starts from rest",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("least_slope", "Slope at which the load just keeps moving.", "deg", "β_0"),
            Output("final_speed", "Speed that the load reaches on a long slope.", "m/s", "v_t"),
            Output("end_speed", "Speed after the length.", "m/s", "v_e"),
            Output("travel_time", "Time for the length.", "s", "t"),
            Output("start_acceleration", "Acceleration without the effect of the rollers.", "m/s**2", "a_0"),
            Output("end_energy", "Energy of motion at the end, for the stop.", "J", "E_k"),
        ),
        formulas=(
            "β_0 = atan(f), a_0 = g·(sin β − f·cos β)",
            "v_t = √(a_0·m·p/m_r)",
            "v_e² = v_t² + (v_0² − v_t²)·exp(−k), k = 2·m_r·L/(m·p)",
            "t = v_t/(2·a_0)·(2·ln((v_t + v_e)/(v_t + v_0)) + k), E_k = m·v_e²/2",
        ),
        assumptions=(
            "Every roller is at rest when the load reaches it and is brought to its speed by friction.",
            "The roller losses are spread evenly along the slope.",
        ),
        limitations=(
            "Loads that follow closely find rollers still turning and run faster than this.",
            "The resistance is an input; it depends on bearings, grease, temperature and the base of the load. Measure it: it is the tangent of the slope at which the load just keeps moving.",
            "The code names 2 deg as usually enough above 5 kg and 3 deg or more for lighter loads.",
        ),
        sources=(
            ROLLER_RUN,
            ROLLER_CODE,
        ),
        related=(
            "mechanical/Z-5301",
            "mechanical/Z-5408",
            "mechanical/Z-5303",
        ),
        formula=_formula,
    )
)
