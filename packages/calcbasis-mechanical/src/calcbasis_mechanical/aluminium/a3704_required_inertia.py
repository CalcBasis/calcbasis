"""mechanical/A-3704 — second moment of area from a deflection limit (mechanics)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import bad, choice, load, need, passes, positive

CALC_ID = "mechanical/A-3704"
CASES = {  # factor of the largest deflection, point load
    "simple_even": (5.0 / 384.0, False),
    "simple_midpoint": (1.0 / 48.0, True),
    "cantilever_even": (1.0 / 8.0, False),
    "cantilever_tip": (1.0 / 3.0, True),
    "fixed_even": (1.0 / 384.0, False),
    "fixed_midpoint": (1.0 / 192.0, True),
    "propped_even": ((39.0 + 55.0 * sqrt(33.0)) / 65536.0, False),
}


def _formula(v, ctx):
    factor, point = CASES[v["case"]]
    span, limit = v["span"], v["span"] / v["span_ratio"]
    if v["deflection_limit"] is not None:
        limit = min(limit, v["deflection_limit"])
    if point:
        force = need(v, "point_load", "A point load") * 1.0e3 * span**3
    else:
        force = need(v, "line_load", "An even load") * span**4
    if force <= 0.0:
        raise bad("There is no load.", "Enter the load of the serviceability check.")
    needed = factor * force / (v["youngs_modulus"] * limit)
    out = {"required_inertia": needed, "limit": limit, "steel_inertia": needed * v["youngs_modulus"] / 210000.0}
    if v["inertia"] is not None:
        out["deflection"] = factor * force / (v["youngs_modulus"] * v["inertia"])
        out["utilization"] = out["deflection"] / limit
        passes(ctx, out["utilization"], "The deflection")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Second moment of area an aluminium beam needs for its deflection limit",
        version="1.0.0",
        summary=(
            "Finds the second moment of area that keeps an aluminium beam within a deflection limit, for "
            "seven common load cases, and the same for steel."
        ),
        keywords=(
            "required moment of inertia aluminium beam deflection",
            "aluminum beam sizing by deflection L/180",
            "stiffness governs aluminium beam",
            "铝合金梁 按挠度 所需惯性矩",
            "铝梁 挠度限值 反算 截面",
        ),
        inputs=(
            choice(
                "case",
                "Supports and load of the beam.",
                "simple_even",
                "simple_midpoint",
                "cantilever_even",
                "cantilever_tip",
                "fixed_even",
                "fixed_midpoint",
                "propped_even",
            ),
            positive("span", "Span, or length of the cantilever.", "mm", "L"),
            load("line_load", "Even load of the serviceability check.", "kN/m", "q", required=False),
            load("point_load", "Point load of the serviceability check.", "kN", "P", required=False),
            positive(
                "span_ratio",
                (
                    "Number n of the limit L/n, such as 180 or 250. For cantilevers codes often count twice the "
                    "length: then enter half the number."
                ),
                "1",
                "n",
                hard_max=2000.0,
            ),
            positive("deflection_limit", "Second limit as a length.", "mm", "δ_max", required=False),
            positive("inertia", "Second moment of area of a chosen section.", "mm**4", "I", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("required_inertia", "Second moment of area that is needed.", "mm**4", "I_req"),
            Output("steel_inertia", "The same for steel with 210000 MPa.", "mm**4", "I_st"),
            Output("limit", "Deflection limit used.", "mm", "δ_lim"),
            Output("deflection", "Deflection of the chosen section.", "mm", "δ"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "δ_lim = min(L/n, δ_max)",
            "even load: I_req = k·q·L⁴/(E·δ_lim); point load: I_req = k·P·L³/(E·δ_lim)",
            "simple: k = 5/384 (even), 1/48 (point); cantilever: 1/8 (even), 1/3 (tip)",
            ("fixed ends: k = 1/384 (even), 1/192 (point); fixed and pinned, even: k = (39 + 55·√33)/65536"),
            "I_st = I_req·E/210000",
            "δ = I_req·δ_lim/I, U = δ/δ_lim",
        ),
        assumptions=(
            "The beam is elastic, with the same section over the length.",
            "Shear strain is left out; it matters for short, deep beams.",
        ),
        limitations=(
            "Use the loads without load factors.",
            "For thin parts that buckle locally, compare I_req with the reduced value of A-3701.",
            "Check strength and buckling as well.",
        ),
        sources=(
            Source(
                title="Largest deflections of beams by elastic bending theory (own derivation)",
                license_status="own_derivation",
                note=(
                    "Integration of the curvature for each load case. For the beam fixed at one end and pinned at "
                    "the other the largest deflection lies (15 − √33)/16 of the span from the fixed end."
                ),
            ),
        ),
        related=(
            "mechanical/A-3701",
            "mechanical/G-8006",
            "mechanical/A-1010",
        ),
        formula=_formula,
    )
)
