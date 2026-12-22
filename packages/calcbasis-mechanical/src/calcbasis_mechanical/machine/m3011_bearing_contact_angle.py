"""mechanical/M-3011 — radial clearance, axial clearance and contact angle of a ball bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-3011"
GROOVE = Source(
    title="Geometry of a ball between two grooves",
    license_status="own_derivation",
    note="The centres of the two groove arcs lie A = r_i + r_e − D_w apart when the ball touches both. Moved apart radially by the "
    "clearance they stand A − G_r/2 apart, so cos α_0 = 1 − G_r/(2·A) when the rings are pushed axially until the balls touch.",
)


def _formula(v, ctx):
    ball = v["ball_diameter"]
    for name in ("inner_groove_radius", "outer_groove_radius"):
        if v[name] <= ball / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} is {v[name]:g} mm, not larger than the ball radius.",
                hint=f"The groove has to be wider than the ball: more than {ball / 2.0:g} mm, often 0.51 to 0.54 times the ball diameter.",
            )
    span = v["inner_groove_radius"] + v["outer_groove_radius"] - ball
    given = exactly_one(CALC_ID, v, "radial_clearance", "axial_clearance", "contact_angle")
    if given == "radial_clearance":
        cosine = 1.0 - v["radial_clearance"] / 1e3 / (2.0 * span)
        if cosine < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the radial clearance is larger than the grooves can hold.",
                hint=f"It has to stay below {2e3 * span:.4g} um for these grooves.",
            )
        angle = math.acos(cosine)
    elif given == "axial_clearance":
        sine = v["axial_clearance"] / 1e3 / (2.0 * span)
        if sine > 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial clearance is larger than the grooves allow.",
                hint=f"It has to stay below {2e3 * span:.4g} um for these grooves.",
            )
        angle = math.asin(sine)
    else:
        angle = math.radians(v["contact_angle"])
    free = 2e3 * span * (1.0 - math.cos(angle))
    working = free - v["clearance_loss"]
    out = {
        "free_angle": math.degrees(angle),
        "free_radial_clearance": free,
        "free_axial_clearance": 2e3 * span * math.sin(angle),
        "groove_centre_distance": span,
        "inner_osculation": v["inner_groove_radius"] / ball,
        "outer_osculation": v["outer_groove_radius"] / ball,
        "working_radial_clearance": working,
    }
    if working >= 0.0:
        after = math.acos(1.0 - working / (2e3 * span))
        out["working_angle"] = math.degrees(after)
        out["working_axial_clearance"] = 2e3 * span * math.sin(after)
        if v["pitch_diameter"] is not None:
            out["tilt"] = math.degrees(out["working_axial_clearance"] / 1e3 / v["pitch_diameter"])
    else:
        ctx.warn(
            "radial_preload", "Fits and heat take away more than the clearance. The bearing runs with radial preload."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ball bearing clearance and contact angle",
        version="1.0.0",
        summary="Free contact angle, radial clearance and axial clearance of a ball bearing from any one of them and the groove radii, "
        "before and after the loss by fits and heat.",
        keywords=(
            "bearing internal clearance",
            "axial clearance from radial clearance",
            "free contact angle",
            "deep groove ball bearing axial play",
            "groove curvature",
            "osculation",
            "径向游隙",
            "轴向游隙",
            "接触角换算",
            "轴承游隙",
            "沟曲率",
        ),
        inputs=(
            positive("ball_diameter", "Diameter of the balls.", "mm", "D_w"),
            positive(
                "inner_groove_radius",
                "Radius of the groove of the inner ring, across the running direction.",
                "mm",
                "r_i",
            ),
            positive(
                "outer_groove_radius",
                "Radius of the groove of the outer ring, across the running direction.",
                "mm",
                "r_e",
            ),
            Param(
                "radial_clearance",
                "Radial clearance, from stop to stop.",
                unit="um",
                symbol="G_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "axial_clearance",
                "Axial clearance, from stop to stop.",
                unit="um",
                symbol="G_a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "contact_angle",
                "Free contact angle.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "clearance_loss",
                "Radial clearance lost by tight fits and by a warmer inner ring; negative for a gain.",
                unit="um",
                symbol="ΔG_r",
                default=0.0,
                default_reason="bearing as delivered",
            ),
            optional("pitch_diameter", "Diameter of the circle of ball centres, for the tilt.", "mm", "D_pw"),
        ),
        outputs=(
            Output("free_angle", "Free contact angle.", "deg", "α_0"),
            Output("free_radial_clearance", "Radial clearance.", "um", "G_r0"),
            Output("free_axial_clearance", "Axial clearance.", "um", "G_a0"),
            Output("working_radial_clearance", "Radial clearance after the loss.", "um", "G_r1"),
            Output("working_axial_clearance", "Axial clearance after the loss.", "um", "G_a1"),
            Output("working_angle", "Free contact angle after the loss.", "deg", "α_1"),
            Output("tilt", "Tilt between the rings for the axial clearance on opposite sides, about.", "deg", "θ"),
            Output("groove_centre_distance", "Distance between the centres of the two groove arcs.", "mm", "A"),
            Output("inner_osculation", "Groove radius of the inner ring over ball diameter.", "1", "f_i"),
            Output("outer_osculation", "Groove radius of the outer ring over ball diameter.", "1", "f_e"),
        ),
        formulas=(
            "A = r_i + r_e − D_w, f_i = r_i/D_w, f_e = r_e/D_w",
            "cos α_0 = 1 − G_r/(2·A) or sin α_0 = G_a/(2·A)",
            "G_r0 = 2·A·(1 − cos α_0), G_a0 = 2·A·sin α_0",
            "G_r1 = G_r0 − ΔG_r, cos α_1 = 1 − G_r1/(2·A), G_a1 = 2·A·sin α_1",
            "θ = G_a1/D_pw",
        ),
        assumptions=(
            "Both rings are round and the bearing carries no load.",
            "All balls have the same diameter.",
        ),
        limitations=(
            "Under load the balls and the rings give way and the contact angle grows.",
            "Groove radii are rarely in catalogues; ask the maker or measure them.",
            "For the tilt the exact contact points are not followed; it is a first value.",
        ),
        sources=(GROOVE,),
        related=("mechanical/M-3113", "mechanical/M-3117", "mechanical/M-3214"),
        formula=_formula,
    )
)
