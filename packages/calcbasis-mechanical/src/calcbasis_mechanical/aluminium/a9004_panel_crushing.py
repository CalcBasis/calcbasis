"""mechanical/A-9004 — crushing of the webs of aluminium roof panels at supports (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, STRENGTH, YOUNG, choice, gb50429, load, outside, passes, positive

CALC_ID = "mechanical/A-9004"


def _formula(v, ctx):
    angle, bearing, thickness = v["web_angle"], v["bearing_length"], v["thickness"]
    if angle < 45.0 * (1.0 - EPS):
        raise outside(CALC_ID, "the web is flatter than 45°.", "Take the resistance from a test.")
    if not 10.0 * (1.0 - EPS) <= bearing <= 200.0 * (1.0 + EPS):
        raise outside(CALC_ID, "the support is not 10 to 200 mm long.", "Take the resistance from a test.")
    end = v["support"] == "end"
    if end:
        bearing = 10.0
    web = (
        (0.06 if end else 0.12)
        * thickness**2
        * sqrt(v["design_strength"] * YOUNG)
        * (0.5 + sqrt(0.02 * bearing / thickness))
        * (2.4 + (angle / 90.0) ** 2)
        / 1.0e3
    )
    total = v["webs"] * web
    passes(ctx, v["reaction"] / total, "The web")
    return {
        "utilization": v["reaction"] / total,
        "resistance": total,
        "web_resistance": web,
        "counted_length": bearing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Web crushing of aluminium panels at supports (GB 50429)",
        version="1.0.0",
        summary=(
            "Local bearing resistance of the webs of an aluminium roof or wall panel over a purlin or clip by "
            "GB 50429-2007, at end and inner supports."
        ),
        keywords=(
            "web crippling aluminium panel",
            "aluminum roof sheet support reaction",
            "web crushing standing seam panel",
            "铝合金面板 腹板 局部受压",
            "铝合金屋面板 支座 承压",
        ),
        inputs=(
            choice("support", "End support or support between two spans.", "end", "inner"),
            load("reaction", "Support force on all webs together.", "kN", "R"),
            positive("webs", "Number of webs that carry it.", "1", "n_w", whole=True),
            positive("thickness", "Thickness of the web.", "mm", "t"),
            positive("bearing_length", "Length of the support along the span.", "mm", "l_c"),
            positive("web_angle", "Angle between the web and the flat of the panel.", "deg", "θ", hard_max=90.0),
            STRENGTH,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Resistance of all webs.", "kN", "R_R"),
            Output("web_resistance", "Resistance of one web, for A-9006.", "kN", "R_w"),
            Output("counted_length", "Length of the support that counts.", "mm", "l_s", intermediate=True),
        ),
        formulas=(
            "R_w = α·t²·√(f·E)·(0.5 + √(0.02·l_s/t))·(2.4 + (θ/90°)²)",
            "α = 0.12, l_s = l_c (inner support); α = 0.06, l_s = 10 mm (end support)",
            "R_R = n_w·R_w, U = R/R_R",
        ),
        assumptions=(
            "E = 70000 MPa. The bend between web and flange has a radius of 5 times the thickness.",
            "At an end support 10 mm count, whatever the real length is, as the code suggests.",
        ),
        limitations=(
            GB_NOTE,
            "Webs at 45° to 90° and supports 10 mm to 200 mm long.",
            "At an inner support the moment acts at the same place: go on with A-9006.",
        ),
        sources=(gb50429("11.3.2 with commentary", "Local bearing resistance of a panel web."),),
        related=("mechanical/A-9003", "mechanical/A-9005", "mechanical/A-9006"),
        formula=_formula,
    )
)
