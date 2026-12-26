"""mechanical/Y-5014 — zones of a sheared edge and clearance."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CUT_EDGE, scope_error

CALC_ID = "mechanical/Y-5014"


def _formula(v, ctx):
    thick = v["thickness"]
    broken = thick - v["rollover"] - v["burnish"]
    if broken < -1.0e-9 * thick:
        raise scope_error(CALC_ID, "rollover and burnish are higher than the sheet.", "Check the measured heights.")
    broken = max(0.0, broken)
    meeting = broken * math.tan(math.radians(v["crack_angle"]))
    if broken == 0.0:
        ctx.warn("all_smooth", "There is no fractured zone: the edge is sheared through, as in fine blanking.")
    elif v["clearance"] < 0.5 * meeting:
        ctx.warn(
            "clearance_small", "The clearance is small: the cracks miss each other and a second smooth zone may form."
        )
    elif v["clearance"] > 2.0 * meeting:
        ctx.warn("clearance_large", "The clearance is large: expect more rollover and a higher burr.")
    if v["burr_limit"] is not None and v["burr"] > v["burr_limit"]:
        ctx.warn("burr_high", "The burr is above the limit: sharpen the edges or correct the clearance.")
    share = 100.0 / thick
    return {
        "fracture_height": broken,
        "rollover_share": v["rollover"] * share,
        "burnish_share": v["burnish"] * share,
        "fracture_share": broken * share,
        "fracture_angle": math.degrees(math.atan2(v["clearance"], broken)),
        "clearance_share": v["clearance"] * share,
        "meeting_clearance": meeting,
        "burr_share": v["burr"] * share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Zones of a sheared edge and clearance",
        version="1.0.0",
        summary="Shares of rollover, burnish and fracture of a sheared edge, the angle of the fracture, and the clearance at which the cracks from punch and die meet.",
        keywords=(
            "sheared edge",
            "burnish",
            "rollover",
            "burr",
            "fracture angle",
            "blanking clearance",
            "冲裁断面",
            "光亮带",
            "塌角",
            "毛刺",
            "断裂带",
            "冲裁间隙",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("rollover", "Height of the rounded edge.", unit="mm", symbol="h_r", hard_min=0.0),
            Param(
                "burnish", "Height of the smooth zone.", unit="mm", symbol="h_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "clearance",
                "Clearance between punch and die on one side.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "burr",
                "Height of the burr.",
                unit="mm",
                symbol="h_g",
                required=False,
                default=0.0,
                default_reason="no burr measured",
                hard_min=0.0,
            ),
            Param(
                "crack_angle",
                "Angle of the crack to the punch direction in this metal.",
                unit="deg",
                symbol="θ",
                required=False,
                default=5.0,
                default_reason="middle of the usual 4 to 6 degrees",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "burr_limit",
                "Largest burr that is allowed.",
                unit="mm",
                symbol="h_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fracture_height", "Height of the fractured zone.", "mm", "h_f"),
            Output("rollover_share", "Rollover over the thickness.", "percent", "x_r"),
            Output("burnish_share", "Smooth zone over the thickness.", "percent", "x_b"),
            Output("fracture_share", "Fractured zone over the thickness.", "percent", "x_f"),
            Output("fracture_angle", "Angle of the fractured zone to the punch direction.", "deg", "θ_f"),
            Output("clearance_share", "Clearance on one side over the thickness.", "percent", "x_c"),
            Output("meeting_clearance", "Clearance at which the cracks from both edges meet.", "mm", "c_0"),
            Output("burr_share", "Burr over the thickness.", "percent", "x_g"),
        ),
        formulas=(
            "h_f = t − h_r − h_b",
            "θ_f = atan(c/h_f)",
            "c_0 = h_f·tan θ",
        ),
        assumptions=(
            "The crack runs straight from the edge of the punch to the edge of the die.",
            "The heights are measured on one cut edge and add up to the thickness.",
        ),
        limitations=(
            "This evaluates a measured edge. It does not predict burr or burnish for a new sheet.",
            "The angle of the crack depends on the metal; take it from a good cut of the same sheet.",
        ),
        sources=(CUT_EDGE,),
        related=(
            "mechanical/Y-5005",
            "mechanical/Y-5001",
            "mechanical/Y-5013",
        ),
        formula=_formula,
    )
)
