"""mechanical/A-9104 — support reactions and local loads on webs of aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from math import radians, sin, sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, GAMMA_1, PROOF, YOUNG, bad, choice, load, need, outside, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9104"


def _formula(v, ctx):
    t, radius, height, slope = v["thickness"], v["corner_radius"], v["web_height"], v["web_angle"]
    if radius > 10.0 * t * (1.0 + EPS) or height > 200.0 * t * sin(radians(slope)) * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the rule covers r/t up to 10 and h_w/t up to 200·sin φ.",
            "Use tests or put cleats at the support.",
        )
    place, distance = v["place"], v["clear_distance"]
    if place == "inner_support":
        category = 2
    else:
        if distance is None:
            raise bad(
                "An end support or a single load needs clear_distance.",
                "Enter the clear distance to the free end or to the nearest support.",
            )
        if place == "end_support" and distance < 40.0 * (1.0 - EPS):
            raise outside(
                CALC_ID,
                "the bearing must be at least 40 mm from the free end.",
                "Let the sheet run on past the support.",
            )
        category = 1 if distance <= 1.5 * height * (1.0 + EPS) else 2
    bearing = min(v["bearing_length"], 200.0)
    if category == 1:
        used = min(bearing, 40.0)
    else:
        one, two = sorted(
            (abs(need(v, "shear_left", "Category 2")), abs(need(v, "shear_right", "Category 2"))), reverse=True
        )
        if one <= 0.0:
            raise bad("Both shear forces are zero.", "Enter the shear forces beside the load or support.")
        beta = (one - two) / (one + two)
        used = bearing if beta <= 0.2 else 10.0 if beta >= 0.3 else bearing + (10.0 - bearing) * (beta - 0.2) / 0.1
        used = min(used, bearing)
    share = 0.075 if category == 1 else 0.15
    force = (
        share
        * t**2
        * sqrt(v["proof_strength"] * YOUNG)
        * (1.0 - 0.1 * sqrt(radius / t))
        * (0.5 + sqrt(0.02 * used / t))
    )
    force *= (2.4 + (slope / 90.0) ** 2) / v["gamma_m1"] / 1.0e3
    out = {"category": float(category), "effective_bearing": used}
    if v["fold_offset"] is not None:
        far, near = v["fold_offset"], need(v, "smaller_offset", "A web with folds")
        if not 2.0 < far / t < 12.0 or near > far:
            raise outside(
                CALC_ID,
                "the folds must lie between 2·t and 12·t from the line of the web.",
                "Treat the web as a plain one if the folds are smaller.",
            )
        limit = 0.95 + 35000.0 * t**2 * near / (
            need(v, "flange_width", "A web with folds") ** 2 * need(v, "first_flat", "A web with folds")
        )
        out["fold_factor"] = min(1.45 - 0.05 * far / t, limit)
        force *= out["fold_factor"]
    out["web_resistance"], out["resistance"] = force, force * v["webs"]
    out["utilization"] = v["force"] / out["resistance"]
    passes(ctx, out["utilization"], "The web")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Support reaction on the webs of aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Resistance of the webs of cold-formed aluminium sheeting to crushing at a support or below a "
            "local load by Eurocode 9 part 1-4."
        ),
        keywords=(
            "web crippling aluminium trapezoidal sheet",
            "support reaction aluminum roof sheeting bearing length",
            "Rw,Rd EN 1999-1-4 6.1.7",
            "欧标 铝压型板 支座反力 腹板压皱",
            "EN 1999-1-4 薄板 局部横向力",
        ),
        inputs=(
            choice(
                "place",
                "Where the force acts. single_load is a load between supports.",
                "inner_support",
                "end_support",
                "single_load",
            ),
            positive(
                "clear_distance",
                (
                    "Clear distance from the bearing to the free end; for a single load to the nearest support or "
                    "free end."
                ),
                "mm",
                "c",
                required=False,
            ),
            positive(
                "bearing_length",
                "Bearing length. Take 10 mm on a round tube or a cold-formed purlin with one web.",
                "mm",
                "s_s",
            ),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            Param("corner_radius", "Inside radius of the corners.", unit="mm", symbol="r", hard_min=0.0),
            positive("web_height", "Height of the web between the mid-lines of the flanges.", "mm", "h_w"),
            Param(
                "web_angle",
                "Slope of the web against the flanges.",
                unit="deg",
                symbol="φ",
                hard_min=45.0,
                hard_max=90.0,
            ),
            PROOF,
            GAMMA_1,
            positive("webs", "Webs that share the force.", "1", "n", whole=True, default=1, default_reason="One web."),
            Param("shear_left", "Shear force on one side of the force.", unit="kN", symbol="V_1", required=False),
            Param(
                "shear_right",
                "Shear force on the other side; zero at an end support.",
                unit="kN",
                symbol="V_2",
                required=False,
            ),
            positive(
                "fold_offset",
                "Web with folds: larger distance of a fold from the straight line of the web.",
                "mm",
                "e_max",
                required=False,
            ),
            Param(
                "smaller_offset",
                "Web with folds: smaller distance of a fold from that line.",
                unit="mm",
                symbol="e_min",
                hard_min=0.0,
                required=False,
            ),
            positive(
                "flange_width",
                "Web with folds: width of the loaded flange along its folds.",
                "mm",
                "b_d",
                required=False,
            ),
            positive(
                "first_flat",
                "Web with folds: height along the slope of the flat part next to the loaded flange.",
                "mm",
                "s_p",
                required=False,
            ),
            load("force", "Design force on these webs.", "kN", "F_Ed", default=0.0, default_reason="Resistance only."),
        ),
        outputs=(
            Output("resistance", "Resistance of all the webs.", "kN", "R_Rd"),
            Output("web_resistance", "Resistance of one web.", "kN", "R_w,Rd"),
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("effective_bearing", "Bearing length used.", "mm", "l_a"),
            Output("category", "Category of the load, 1 or 2.", "1", "k"),
            Output("fold_factor", "Factor for folds in the web.", "1", "κ_a,s", intermediate=True),
        ),
        formulas=(
            "R_w,Rd = α·t²·√(f_o·E)·(1 − 0.1·√(r/t))·(0.5 + √(0.02·l_a/t))·(2.4 + (φ/90)²)/γ_M1",
            "category 1: α = 0.075, l_a = s_s ≤ 40 mm; category 2: α = 0.15",
            "category 2: l_a = s_s if β_v ≤ 0.2, 10 mm if β_v ≥ 0.3, between them in a straight line",
            "β_v = (|V_1| − |V_2|)/(|V_1| + |V_2|), larger force first",
            "folds: κ_a,s = 1.45 − 0.05·e_max/t ≤ 0.95 + 35000·t²·e_min/(b_d²·s_p)",
        ),
        assumptions=(
            (
                "Category 1 is taken up to a clear distance of 1.5·h_w. The code prints 1.5·h_w/t, which has no "
                "unit of length."
            ),
        ),
        limitations=(
            SHEET_NOTE,
            "Check the moment at the same place in mechanical/A-9105.",
            "Not needed where a cleat carries the reaction and keeps the web in shape.",
        ),
        sources=(en1999_4("6.1.7", "Local transverse forces on webs."),),
        related=(
            "mechanical/A-9103",
            "mechanical/A-9105",
            "mechanical/A-9004",
        ),
        formula=_formula,
    )
)
