"""mechanical/Y-2310 — pitch diameter of a thread measured over three wires."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RED_SEAL, THREAD, one_of, scope_error

CALC_ID = "mechanical/Y-2310"


def _formula(v, ctx):
    half, pitch = math.radians(v["thread_angle"] / 2.0), v["pitch"]
    best = pitch / (2.0 * math.cos(half))
    wire = best if v["wire_diameter"] is None else v["wire_diameter"]
    sharp = pitch / (2.0 * math.tan(half))
    contact = (wire - best) * math.cos(half) ** 2 / (2.0 * math.sin(half))
    if not -sharp / 4.0 <= contact <= 3.0 * sharp / 8.0:
        raise scope_error(
            CALC_ID,
            "this wire does not touch the straight part of the flanks.",
            f"Take a wire close to {best:.4g} mm.",
        )
    over = wire * (1.0 + 1.0 / math.sin(half)) - sharp
    if one_of(CALC_ID, v, ("pitch_diameter", "measurement")) == "pitch_diameter":
        d2 = v["pitch_diameter"]
    else:
        d2 = v["measurement"] - over
    if d2 <= sharp:
        raise scope_error(CALC_ID, "the pitch diameter is too small for this pitch.", "Check the size measured.")
    if d2 + over <= d2 + 3.0 * sharp / 4.0:
        ctx.warn("wires_below_crest", "The wires do not stand out over a full thread crest; take thicker wires.")
    lead = math.degrees(math.atan2(v["starts"] * pitch, math.pi * d2))
    if lead > 5.0:
        ctx.warn("steep_thread", "The lead angle is above 5°: correct the measurement for the lead.")
    return {
        "best_wire": best,
        "wire_used": wire,
        "measurement": d2 + over,
        "pitch_diameter": d2,
        "contact_offset": contact,
        "lead_angle": lead,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pitch diameter of a thread measured over three wires",
        version="1.0.0",
        summary="Best wire diameter, measurement over three wires for a given pitch diameter, or the pitch diameter from the measurement, for any symmetrical thread angle.",
        keywords=(
            "three wire method",
            "pitch diameter",
            "measurement over wires",
            "best wire size",
            "三针法",
            "三针测量",
            "螺纹中径测量",
            "最佳针径",
        ),
        inputs=(
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thread_angle",
                "Angle between the flanks.",
                unit="deg",
                symbol="α",
                required=False,
                default=60.0,
                default_reason="ISO metric and unified threads",
                hard_max=120.0,
                hard_min=10.0,
            ),
            Param(
                "wire_diameter",
                "Diameter of the wires; without it the best size is used.",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch_diameter",
                "Pitch diameter. Give this or measurement.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "measurement",
                "Size measured over the wires. Give this or pitch_diameter.",
                unit="mm",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starts",
                "Number of starts, for the lead angle.",
                symbol="z_s",
                required=False,
                default=1.0,
                default_reason="single start",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("best_wire", "Wire that touches the flanks at the pitch line.", "mm", "w_b"),
            Output("wire_used", "Wire used for the results.", "mm", "w"),
            Output("measurement", "Size over the wires.", "mm", "M"),
            Output("pitch_diameter", "Pitch diameter.", "mm", "d_2"),
            Output("contact_offset", "Height of the contact above the pitch line; negative is below.", "mm", "e"),
            Output("lead_angle", "Lead angle at the pitch line.", "deg", "ψ"),
        ),
        formulas=(
            "w_b = P/(2·cos(α/2))",
            "M = d_2 + w·(1 + 1/sin(α/2)) − P/(2·tan(α/2))",
            "e = w·cos²(α/2)/(2·sin(α/2)) − P/(4·tan(α/2))",
            "tan ψ = z_s·P/(π·d_2)",
        ),
        assumptions=(
            "The three wires are equal and lie in the grooves as in a section through the axis; the lead angle is neglected.",
            "The straight flanks reach from 3/8 of the sharp height above the pitch line to 1/4 below it.",
        ),
        limitations=(
            "The lead angle and the measuring force change the size by a few micrometres on usual single start threads; for gauges both must be corrected.",
            "The result is the simple pitch diameter. Errors of pitch and flank angle are not seen by the wires.",
        ),
        sources=(
            RED_SEAL,
            THREAD,
        ),
        related=(
            "mechanical/B-01",
            "mechanical/B-57",
            "mechanical/M-4102",
        ),
        formula=_formula,
    )
)
