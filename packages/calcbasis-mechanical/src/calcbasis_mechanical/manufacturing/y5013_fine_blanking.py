"""mechanical/Y-5013 — forces in fine blanking."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FINE_RATIOS, SHEAR_LOAD, scope_error

CALC_ID = "mechanical/Y-5013"


def _formula(v, ctx):
    shear = v["perimeter"] * v["thickness"] * v["shear_strength"] / 1000.0
    ring, counter = v["ring_share"] * shear, v["counter_share"] * shear
    out = {
        "shear_force": shear,
        "ring_force": ring,
        "counter_force": counter,
        "total_force": shear + ring + counter,
    }
    if v["part_area"] is not None:
        if v["perimeter"] ** 2 < 4.0 * math.pi * v["part_area"] * (1.0 - 1.0e-9):
            raise scope_error(
                CALC_ID, "no part of this area has so short an outline.", "Check perimeter and part_area."
            )
        out["counter_pressure"] = counter * 1000.0 / v["part_area"]
    if v["press_capacity"] is not None:
        out["press_use"] = out["total_force"] / v["press_capacity"]
        if out["press_use"] > 1.0:
            ctx.warn("press_too_small", "The three forces together are more than the press can give.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forces in fine blanking",
        version="1.0.0",
        summary="Shearing force, force of the V-ring, force of the counter punch and the press load of a fine blanked part.",
        keywords=(
            "fine blanking",
            "V-ring force",
            "counter punch",
            "press load",
            "精密冲裁",
            "精冲",
            "压边力",
            "反压力",
            "齿圈压板",
        ),
        inputs=(
            Param(
                "perimeter",
                "Length of the cut, outside and inside.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Shear strength of the sheet.",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ring_share",
                "Force of the V-ring over the shearing force.",
                symbol="k_r",
                required=False,
                default=0.3,
                default_reason="standard condition of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "counter_share",
                "Force of the counter punch over the shearing force.",
                symbol="k_c",
                required=False,
                default=0.3,
                default_reason="standard condition of the source",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "part_area",
                "Area of the part, on which the counter punch presses.",
                unit="mm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "press_capacity",
                "Total force of the press.",
                unit="kN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_force", "Shearing force.", "kN", "F_s"),
            Output("ring_force", "Force of the V-ring.", "kN", "F_r"),
            Output("counter_force", "Force of the counter punch.", "kN", "F_c"),
            Output("total_force", "Load of the press.", "kN", "F"),
            Output("counter_pressure", "Pressure of the counter punch on the part.", "MPa", "p_c"),
            Output("press_use", "Load over the capacity of the press.", "1", "x"),
        ),
        formulas=(
            "F_s = L·t·τ",
            "F_r = k_r·F_s, F_c = k_c·F_s",
            "F = F_s + F_r + F_c",
        ),
        assumptions=(
            "The three forces act at the same time and all of them load the ram.",
            "The whole thickness is sheared at once.",
        ),
        limitations=(
            "The shares of 30 % are the standard condition of one study; makers of tools use other values for thick or hard sheet.",
            "The clearance, about 0.5 % of the thickness in fine blanking, is not checked.",
        ),
        sources=(
            SHEAR_LOAD,
            FINE_RATIOS,
        ),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5002",
            "mechanical/Y-5005",
            "mechanical/Y-5014",
        ),
        formula=_formula,
    )
)
