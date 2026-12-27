"""mechanical/A-5303 — lengthwise web stiffener (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, KSI, aa1967
from ._en1999 import EPS, choice, positive

CALC_ID = "mechanical/A-5303"
INCH = 25.4


def _formula(v, ctx):
    height, t, spacing = v["height"] / INCH, v["thickness"] / INCH, v["spacing"] / INCH
    side = 1.0 if v["sides"] == "both" else 3.5
    share = v["stiffener_area"] / (v["height"] * v["thickness"])
    needed = (
        2.0e-6 * side * v["flange_stress"] / KSI * t * height**3 * ((1.0 + 6.0 * share) * (spacing / height) ** 2 + 0.4)
    )
    needed *= INCH**4
    out = {"required_inertia": needed, "side_factor": side, "stiffener_level": 0.4 * v["neutral_height"]}
    if v["inertia"] is not None:
        out["utilization"] = needed / v["inertia"]
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The stiffener is not stiff enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lengthwise stiffener of aluminium webs (US 1967 edition)",
        version="1.0.1",
        summary=(
            "Place and required second moment of area of a lengthwise stiffener on the compression side of "
            "an aluminium web, by the 1967 US specification."
        ),
        keywords=(
            "aluminum horizontal web stiffener",
            "longitudinal stiffener aluminum girder web 1967",
            "web stiffener moment of inertia aluminum bending",
            "铝合金 美标 水平加劲肋 腹板",
            "铝合金 腹板 纵向加劲肋 惯性矩",
        ),
        inputs=(
            positive("height", "Clear height of the web between the flanges.", "mm", "h"),
            positive("thickness", "Thickness of the web.", "mm", "t"),
            positive("spacing", "Distance between upright stiffeners.", "mm", "s"),
            positive("stiffener_area", "Gross area of the lengthwise stiffener.", "mm**2", "A_h"),
            positive("flange_stress", "Compressive stress at the toe of the flange.", "MPa", "f"),
            positive(
                "neutral_height", "Distance from the toe of the compression flange to the neutral axis.", "mm", "h_c"
            ),
            choice(
                "sides",
                "both for equal stiffeners on both sides of the web, one for a stiffener on one side.",
                "both",
                "one",
            ),
            positive(
                "inertia",
                (
                    "Actual second moment of area: about the middle of the web for a pair, about the web face for a "
                    "single one."
                ),
                "mm**4",
                "I",
                required=False,
            ),
        ),
        outputs=(
            Output("required_inertia", "Required second moment of area.", "mm**4", "I_h"),
            Output("utilization", "Required over actual value; at most 1.", "1", "U"),
            Output(
                "stiffener_level",
                "Distance from the toe of the compression flange to the centroid of the stiffener.",
                "mm",
                "h_s",
            ),
            Output("side_factor", "Factor for the sides.", "1", "α"),
        ),
        formulas=(
            "I_h = 2·10⁻⁶·α·f·t·h³·((1 + 6·A_h/(h·t))·(s/h)² + 0.4), in inches and ksi",
            "α = 1 (both sides) or 3.5 (one side)",
            "h_s = 0.4·h_c",
            "U = I_h/I",
        ),
        assumptions=("With this stiffener the web may use the higher stress of A-3204, web_with_stiffener.",),
        limitations=(
            AA_NOTE,
            "The text of the specification places the stiffener at 0.4 of the distance to the toe of the tension flange. Its table draws 0.4 of the distance to the neutral axis, which is used here.",
        ),
        sources=(aa1967("Section 4.5", "Horizontal stiffeners for shear webs."),),
        related=(
            "mechanical/A-3204",
            "mechanical/A-5302",
            "mechanical/A-5301",
        ),
        formula=_formula,
    )
)
