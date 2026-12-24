"""mechanical/A-5302 — upright web stiffeners (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, STRUCTURE, aa1967, factor
from ._en1999 import EPS, load, positive

CALC_ID = "mechanical/A-5302"
INCH, KIP = 25.4, 4.4482216152605


def _formula(v, ctx):
    height, spacing = v["height"] / INCH, v["spacing"] / INCH
    share = spacing / height
    shear = v["shear_force"] / KIP
    n_a = factor("appearance", v["structure"])
    if share <= 0.4:
        needed = n_a * shear * height**2 / 22400.0 * share
    else:
        needed = n_a * shear * height**2 / 140000.0 / share
    needed *= INCH**4
    out = {"shear_inertia": needed, "spacing_ratio": share}
    if v["point_load"] is not None:
        needed += (
            v["point_load"] * 1.0e3 * v["height"] ** 2 * factor("ultimate", v["structure"]) / (pi**2 * v["modulus"])
        )
    out["required_inertia"] = needed
    if v["inertia"] is not None:
        out["utilization"] = needed / v["inertia"]
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The stiffener is not stiff enough.")
    if v["leg_width"] is not None:
        out["least_thickness"] = v["leg_width"] / 12.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Upright stiffeners of aluminium webs (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Required second moment of area of upright stiffeners on an aluminium web against shear "
            "buckling and under a point load or support reaction, by the 1967 US specification."
        ),
        keywords=(
            "aluminum vertical web stiffener moment of inertia",
            "aluminum bearing stiffener 1967",
            "stiffener spacing aluminum girder shear",
            "铝合金 美标 竖向加劲肋 惯性矩",
            "铝合金 支承加劲肋 美标",
        ),
        inputs=(
            positive("height", "Clear height of the web, also with a lengthwise stiffener.", "mm", "h"),
            positive(
                "spacing",
                "Spacing: clear between pairs, or between the fastener lines of single stiffeners.",
                "mm",
                "s",
            ),
            load("shear_force", "Shear force at the stiffener.", "kN", "V"),
            positive(
                "point_load", "Load or reaction at the stiffener, for a bearing stiffener.", "kN", "P", required=False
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
            positive(
                "leg_width", "Clear width of the outstanding leg, for its least thickness.", "mm", "b_s", required=False
            ),
            MODULUS,
            STRUCTURE,
        ),
        outputs=(
            Output("required_inertia", "Required second moment of area.", "mm**4", "I_req"),
            Output("shear_inertia", "Part for shear buckling.", "mm**4", "I_s"),
            Output("utilization", "Required over actual value; at most 1.", "1", "U"),
            Output("least_thickness", "Least thickness of an outstanding leg with a free edge.", "mm", "t_s"),
            Output("spacing_ratio", "Spacing over height.", "1", "s/h"),
        ),
        formulas=(
            "s/h ≤ 0.4: I_s = (n_a·V·h²/22400)·(s/h), in inches and kips",
            "s/h ≥ 0.4: I_s = (n_a·V·h²/140000)·(h/s), in inches and kips",
            "I_req = I_s, with a point load I_s + P·h²·n_u/(π²·E)",
            "U = I_req/I",
            "t_s = b_s/12",
        ),
        assumptions=(
            ("Stiffeners reach from flange to flange. At point loads and supports they fit tightly or are welded."),
        ),
        limitations=(
            AA_NOTE,
            (
                "The specification gives n_a = 1.2 for this formula; for bridges the larger factor of its table "
                "is used here."
            ),
            "The bearing stress at the ends must be checked too (A-6208).",
        ),
        sources=(aa1967("Section 4.6", "Vertical stiffeners for shear webs."),),
        related=(
            "mechanical/A-3404",
            "mechanical/A-5303",
            "mechanical/A-5301",
        ),
        formula=_formula,
    )
)
