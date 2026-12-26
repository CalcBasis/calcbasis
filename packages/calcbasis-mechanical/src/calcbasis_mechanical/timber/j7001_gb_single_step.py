"""mechanical/J-7001 — single step joint of a timber truss (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    GB_SCOPE,
    GB_STEP_SINGLE,
    STEP_ANGLE,
    STEP_FC90,
    STEP_FORCE,
    STEP_PRODUCT,
    gb50005,
    gb_inclined_strength,
    gb_step_depth_ok,
    on_line,
    scope_error,
)

CALC_ID = "mechanical/J-7001"


def _formula(v, ctx):
    notch, width = v["notch_depth"], v["width"]
    normal = gb_inclined_strength(CALC_ID, v["compressive_strength"], v["bearing_strength"], v["angle"])
    cosine = math.cos(math.radians(v["angle"]))
    if v["shear_length"] < 4.5 * notch * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "the shear plane is shorter than 4.5 times the notch.", "Lengthen the end of the chord."
        )
    gb_step_depth_ok(ctx, v, notch)
    length = min(v["shear_length"], 8.0 * notch)
    factor = on_line(length / notch, *GB_STEP_SINGLE)
    bearing = 1000.0 * v["force"] * cosine / (width * notch)
    shear = 1000.0 * v["force"] * cosine / (width * length)
    uses = bearing / normal, shear / (factor * v["shear_strength"])
    if max(uses) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "utilization": max(uses),
        "bearing_utilization": uses[0],
        "shear_utilization": uses[1],
        "bearing_stress": bearing,
        "inclined_strength": normal,
        "shear_stress": shear,
        "shear_factor": factor,
        "capacity": v["force"] / max(uses),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Single step joint of a timber truss (GB 50005)",
        version="1.0.0",
        summary="Bearing on the notch and shear along the end of the chord for a strut that is let into a chord with one step.",
        keywords=(
            "step joint",
            "notched joint",
            "rafter",
            "tie beam",
            "birdsmouth",
            "单齿连接",
            "齿连接",
            "齿深",
            "剪面长度",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            STEP_FORCE,
            STEP_ANGLE,
            Param(
                "notch_depth",
                "Depth of the notch, at right angles to the chord.",
                unit="mm",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the chord at the notch, which bears and shears.",
                unit="mm",
                symbol="b_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth of the chord.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_length",
                "Length of the shear plane from the notch to the end of the chord.",
                unit="mm",
                symbol="l_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STEP_FC90,
            Param(
                "shear_strength",
                "Design shear strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STEP_PRODUCT,
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("bearing_utilization", "Utilization of the bearing face.", "1", "U_c"),
            Output("shear_utilization", "Utilization of the shear plane.", "1", "U_v"),
            Output("bearing_stress", "Stress on the face of the notch.", "MPa", "σ"),
            Output("inclined_strength", "Bearing strength of the chord at the angle of the strut.", "MPa", "f_cα"),
            Output("shear_stress", "Mean shear stress on the shear plane.", "MPa", "τ"),
            Output("shear_factor", "Factor for the uneven shear along the plane.", "1", "ψ_v"),
            Output("capacity", "Largest design force in the strut.", "kN", "N_u"),
        ),
        formulas=(
            "N/A_c ≤ f_cα, A_c = b_v·h_c/cos α",
            "N·cos α/(l_v·b_v) ≤ ψ_v·f_v, l_v ≤ 8·h_c",
            "ψ_v = 0.95, 0.89, 0.77, 0.70, 0.64 for l_v/h_c = 4.5, 5, 6, 7, 8",
        ),
        assumptions=(
            "The face of the notch is at right angles to the strut and its axis meets the middle of the face.",
            "The chord governs in bearing, because the strut bears along its grain.",
            "Factors between two table values lie on a straight line.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strengths from mechanical/J-5001 and adjust them with mechanical/J-5002.",
            "Check the net section of the chord on its own, for example with mechanical/J-6001 or J-6201.",
            "With wet timber the end of the chord must be 50 mm longer than calculated.",
            "The joint needs a safety bolt, see mechanical/J-7003. It does not add to the strength.",
        ),
        sources=(
            gb50005("6.1.1, 6.1.2, Table 6.1.2", "Equations 6.1.2-1 and 6.1.2-2."),
            gb50005("4.3.3", "Bearing at an angle to the grain."),
        ),
        related=(
            "mechanical/J-7002",
            "mechanical/J-7003",
            "mechanical/J-5003",
            "mechanical/J-6201",
        ),
        formula=_formula,
    )
)
