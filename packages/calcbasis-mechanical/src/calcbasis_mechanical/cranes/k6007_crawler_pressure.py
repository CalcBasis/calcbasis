"""mechanical/K-6007 — ground pressure below the tracks of a crawler crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-6007"


def track(load: float, offset: float, length: float, width: float) -> tuple[float, float, float]:
    """Largest and smallest pressure (kPa) and length in contact (m) below one track."""
    mean = load / (length * width)
    if abs(offset) <= length / 6.0:
        change = 6.0 * abs(offset) / length
        return mean * (1.0 + change), mean * (1.0 - change), length
    contact = 3.0 * (length / 2.0 - abs(offset))
    return 2.0 * load / (contact * width), 0.0, contact


def _formula(v, ctx):
    length, gauge, width = v["track_length"], v["track_gauge"], v["shoe_width"]
    weight = v["total_mass"] * GRAVITY
    radius, base = v["centre_radius"], v["base_offset"]

    def at(angle: float):
        turn = math.radians(angle)
        along, across = base + radius * math.cos(turn), radius * math.sin(turn)
        if abs(along) >= length / 2.0 * (1.0 - 1e-9) or abs(across) >= gauge / 2.0 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the crane tips over with the boom at {angle:.4g}°.",
                hint="The centre of all masses must stay between the tracks and between their ends.",
            )
        loads = [weight * (0.5 + side * across / gauge) for side in (1.0, -1.0)]
        return loads, [track(load, along, length, width) for load in loads]

    if v["slew_angle"] is not None:
        worst = v["slew_angle"]
    else:
        worst = max((k * 0.25 for k in range(721)), key=lambda angle: round(max(p[0] for p in at(angle)[1]), 9))
    loads, pressures = at(worst)
    index = 0 if pressures[0][0] >= pressures[1][0] else 1
    peak, low, contact = pressures[index]
    if contact < length:
        ctx.warn("track_lifts", "A part of the tracks has no pressure. The load rests on the rest of their length.")
    result = {
        "largest_pressure": peak,
        "smallest_pressure": low,
        "contact_length": contact,
        "other_track_pressure": pressures[1 - index][0],
        "track_load": loads[index],
        "other_track_load": loads[1 - index],
        "mean_pressure": weight / (2.0 * length * width),
        "worst_angle": worst,
        "peak_ratio": peak * 2.0 * length * width / weight,
    }
    if v["allowable_pressure"] is not None:
        result["utilization"] = 100.0 * peak / v["allowable_pressure"]
        if peak > v["allowable_pressure"] * (1.0 + 1e-9):
            ctx.warn("ground_overloaded", "The pressure is above the allowable value. Use mats or shorten the radius.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crawler crane ground pressure",
        version="1.0.0",
        summary="Pressure below both tracks of a crawler crane, even, trapezoidal or triangular, from the total mass and the place of its centre, for one slew angle or the worst one.",
        keywords=(
            "crawler crane ground pressure",
            "track pressure crane",
            "ground bearing pressure crawler",
            "triangular track pressure",
            "履带吊 接地比压",
            "履带 接地压力",
            "履带起重机 地基压力",
        ),
        inputs=(
            positive("total_mass", "Crane with counterweight, boom and load.", "t", "m"),
            Param(
                "centre_radius",
                "Centre of all masses from the slew axis, toward the boom. Negative if it lies on the side of the counterweight.",
                unit="m",
                symbol="r",
            ),
            positive("track_length", "Length of a track on the ground.", "m", "L"),
            positive("track_gauge", "Distance between the centre lines of the tracks.", "m", "B"),
            positive("shoe_width", "Width of the track shoes.", "m", "b"),
            Param(
                "base_offset",
                "Slew axis in front of the middle of the tracks.",
                unit="m",
                symbol="x_0",
                default=0.0,
                default_reason="in the middle",
            ),
            Param(
                "slew_angle",
                "Direction of the boom: 0 along the tracks, 90 over a side. Empty: worst direction.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-360.0,
                hard_max=360.0,
            ),
            positive("allowable_pressure", "Allowable pressure of the ground.", "kPa", "p_a", required=False),
        ),
        outputs=(
            Output("largest_pressure", "Largest pressure at the end of the loaded track.", "kPa", "p_max"),
            Output("smallest_pressure", "Pressure at the other end of this track.", "kPa", "p_min"),
            Output("contact_length", "Length of this track with pressure.", "m", "L_c"),
            Output("other_track_pressure", "Largest pressure below the other track.", "kPa", "p_2"),
            Output("track_load", "Load of the loaded track.", "kN", "N_1"),
            Output("other_track_load", "Load of the other track.", "kN", "N_2"),
            Output("mean_pressure", "Mean pressure of both tracks.", "kPa", "p_m"),
            Output("worst_angle", "Slew angle of these values.", "deg", "φ_w"),
            Output("peak_ratio", "Largest pressure over the mean pressure.", "1", "κ"),
            Output("utilization", "Largest pressure over the allowable one.", "percent", "η"),
        ),
        formulas=(
            "W = m·g, e = x_0 + r·cos φ, s = r·sin φ",
            "N_1 = W·(1/2 + |s|/B), N_2 = W − N_1",
            "|e| ≤ L/6: p_max = N_1/(L·b)·(1 + 6·|e|/L), p_min = N_1/(L·b)·(1 − 6·|e|/L), L_c = L",
            "|e| > L/6: L_c = 3·(L/2 − |e|), p_max = 2·N_1/(L_c·b), p_min = 0",
            "p_m = W/(2·L·b), κ = p_max/p_m, η = p_max/p_a",
        ),
        assumptions=(
            "The tracks are stiff and the ground gives way evenly, so the pressure changes in a straight line.",
            "Without a slew angle the page tries every quarter of a degree from 0° to 180°.",
        ),
        limitations=(
            "Below the rollers the pressure is higher than this straight line, most of all on hard ground.",
            "Wind, slewing and lifting dynamics move the centre further out. Include them in the radius.",
            "The allowable pressure comes from a soil expert. Settlement and slopes are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6004", "mechanical/K-7003", "mechanical/K-6001"),
        formula=_formula,
    )
)
