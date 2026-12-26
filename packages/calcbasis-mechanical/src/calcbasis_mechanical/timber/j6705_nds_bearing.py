"""mechanical/J-6705 — bearing of wood across and at an angle to the grain (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, missing, nds2024

CALC_ID = "mechanical/J-6705"


def _formula(v, ctx):
    across = v["bearing_strength"] * (0.73 if v["small_deformation"] == "yes" else 1.0)
    factor = 1.0
    if v["position"] == "inner" and v["length"] < 152.4 * (1 - 1e-9):
        factor = (v["length"] + 9.525) / v["length"]

    def at_angle(strength: float) -> float:
        if v["angle"] == 90.0:
            return strength
        along = v["compressive_strength"]
        if along is None:
            raise missing(CALC_ID, "a force at an angle needs compressive_strength.", "Give F_c*.")
        sine = math.sin(math.radians(v["angle"])) ** 2
        return along * strength / (along * sine + strength * (1.0 - sine))

    allowed = at_angle(factor * across)
    area = v["width"] * v["length"] if v["area"] is None else v["area"]
    stress = 1000.0 * v["force"] / area
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wood is crushed at the bearing.")
    if v["angle"] == 0.0 and stress > 0.75 * allowed:
        ctx.warn("metal_plate", "Above 75 % of F_c* end grain must bear on a metal plate.")
    return {
        "utilization": stress / allowed,
        "stress": stress,
        "design_strength": allowed,
        "bearing_area_factor": factor,
        "design_load": allowed * area / 1000.0,
        "needed_length": 1000.0 * v["force"] / (v["width"] * at_angle(across)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing of wood across and at an angle to the grain (NDS)",
        version="1.0.0",
        summary="Bearing stress on wood across, along or at an angle to the grain with the bearing area factor, and the bearing length that is needed.",
        keywords=(
            "bearing",
            "bearing area factor",
            "Cb",
            "compression perpendicular to grain",
            "Hankinson",
            "support length",
            "横纹承压",
            "斜纹承压",
            "承压面积系数",
            "支承长度",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param("force", "Force on the bearing.", unit="kN", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of the bearing, across the grain.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the bearing along the grain, or diameter of a washer.",
                unit="mm",
                symbol="l_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Adjusted compression design value across the grain, without C_b.",
                unit="MPa",
                symbol="F_c⊥'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "end: within 76 mm of the end of the member. inner: farther from it.",
                kind="choice",
                choices=("end", "inner"),
                required=False,
                default="end",
                default_reason="the safe case",
            ),
            Param(
                "angle",
                "Angle between the force and the grain.",
                unit="deg",
                symbol="θ",
                required=False,
                default=90.0,
                default_reason="across the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "compressive_strength",
                "Compression design value along the grain with all factors but C_P, for a force at an angle.",
                unit="MPa",
                symbol="F_c*",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Net bearing area, if it is not width times length.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_deformation",
                "yes: design for a dent of 0.02 in instead of 0.04 in.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the usual limit",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("stress", "Bearing stress.", "MPa", "f_p"),
            Output("design_strength", "Design value for this direction.", "MPa", "F_θ'"),
            Output("bearing_area_factor", "Bearing area factor.", "1", "C_b"),
            Output("design_load", "Force the bearing can carry.", "kN", "P_r"),
            Output("needed_length", "Length that is needed at this width, without C_b.", "mm", "l_n"),
        ),
        formulas=(
            "P/(b·l_b) ≤ F_θ'",
            "C_b = (l_b + 0.375 in)/l_b for l_b < 6 in, 3 in or more from the end",
            "F_θ' = F_c*·F_c⊥'/(F_c*·sin² θ + F_c⊥'·cos² θ)",
            "dent of 0.02 in: 0.73·F_c⊥",
        ),
        assumptions=(
            "The stress is even over the bearing; the slope of a bent beam does not count, as 3.10.2 states.",
        ),
        limitations=(
            NDS_SCOPE,
            "The design value across the grain rests on a dent of 0.04 in, not on failure, so it takes no load duration factor.",
            "The reduced value for 0.02 in is given for sawn lumber.",
        ),
        sources=(nds2024("3.10, 4.2.6, Appendix J", "Bearing, the bearing area factor and the Hankinson formula."),),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6702",
            "mechanical/J-5303",
            "mechanical/J-5203",
        ),
        formula=_formula,
    )
)
