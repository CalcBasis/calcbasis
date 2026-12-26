"""mechanical/J-7002 — double step joint of a timber truss (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    GB_SCOPE,
    GB_STEP_DOUBLE,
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

CALC_ID = "mechanical/J-7002"


def _formula(v, ctx):
    first, notch, width = v["first_notch"], v["notch_depth"], v["width"]
    normal = gb_inclined_strength(CALC_ID, v["compressive_strength"], v["bearing_strength"], v["angle"])
    cosine = math.cos(math.radians(v["angle"]))
    if v["shear_length"] < 6.0 * notch * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            "Table 6.1.3 starts at a shear plane of 6 times the second notch.",
            "Lengthen the end of the chord or make the notch shallower.",
        )
    if notch < first + 20.0 - 1e-9:
        raise scope_error(
            CALC_ID, "the second notch must be at least 20 mm deeper than the first.", "Change the notches."
        )
    gb_step_depth_ok(ctx, v, first)
    gb_step_depth_ok(ctx, v, notch)
    length = min(v["shear_length"], 10.0 * notch)
    factor = on_line(length / notch, *GB_STEP_DOUBLE)
    bearing = 1000.0 * v["force"] * cosine / (width * (first + notch))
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
        name="Double step joint of a timber truss (GB 50005)",
        version="1.0.0",
        summary="Bearing on both notches and shear behind the second one for a strut that is let into a chord with two steps.",
        keywords=(
            "double step joint",
            "two steps",
            "notched joint",
            "双齿连接",
            "齿连接",
            "第二齿",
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
                "first_notch",
                "Depth of the first notch, the one nearer to the end of the chord.",
                unit="mm",
                symbol="h_c1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_depth",
                "Depth of the second notch.",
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
                "Length of the shear plane from the second notch to the end of the chord.",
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
            Output("bearing_utilization", "Utilization of the two bearing faces.", "1", "U_c"),
            Output("shear_utilization", "Utilization of the shear plane.", "1", "U_v"),
            Output("bearing_stress", "Stress on the faces of the notches.", "MPa", "σ"),
            Output("inclined_strength", "Bearing strength of the chord at the angle of the strut.", "MPa", "f_cα"),
            Output("shear_stress", "Mean shear stress on the shear plane.", "MPa", "τ"),
            Output("shear_factor", "Factor for the uneven shear along the plane.", "1", "ψ_v"),
            Output("capacity", "Largest design force in the strut.", "kN", "N_u"),
        ),
        formulas=(
            "N/A_c ≤ f_cα, A_c = b_v·(h_c1 + h_c)/cos α",
            "N·cos α/(l_v·b_v) ≤ ψ_v·f_v, l_v ≤ 10·h_c",
            "ψ_v = 1.0, 0.93, 0.85, 0.71 for l_v/h_c = 6, 7, 8, 10",
        ),
        assumptions=(
            "Both faces are at right angles to the strut.",
            "The whole shear force goes into the plane behind the second notch.",
            "Factors between two table values lie on a straight line.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strengths from mechanical/J-5001 and adjust them with mechanical/J-5002.",
            "The shear plane of the first notch must be at least 4.5 times as long as that notch is deep.",
            "Check the net section of the chord on its own, for example with mechanical/J-6001 or J-6201.",
            "The joint needs safety bolts, usually two, see mechanical/J-7003.",
        ),
        sources=(
            gb50005("6.1.1, 6.1.3, Table 6.1.3", "Two steps, with equations 6.1.2-1 and 6.1.2-2."),
            gb50005("4.3.3", "Bearing at an angle to the grain."),
        ),
        related=(
            "mechanical/J-7001",
            "mechanical/J-7003",
            "mechanical/J-5003",
            "mechanical/J-6201",
        ),
        formula=_formula,
    )
)
