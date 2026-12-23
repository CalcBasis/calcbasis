"""mechanical/A-3103 — elastic critical moment of aluminium beams (EN 1999-1-1 annex I)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, EPS, SHEAR, YOUNG, bad, choice, en1999, load, need, outside, positive

CALC_ID = "mechanical/A-3103"

# Table I.2, simply supported in the plane of the load, |psi_f| <= 0.9: (kz, kw) -> C10, C11, C2
SPAN = {
    "uniform_load": {
        (1.0, 1.0): (1.127, 1.132, 0.459),
        (1.0, 0.5): (1.128, 1.231, 0.391),
        (0.5, 1.0): (0.947, 0.997, 0.407),
        (0.5, 0.5): (0.947, 0.970, 0.310),
    },
    "midspan_load": {
        (1.0, 1.0): (1.348, 1.363, 0.553),
        (1.0, 0.5): (1.349, 1.452, 0.580),
        (0.5, 1.0): (1.030, 1.087, 0.449),
        (0.5, 0.5): (1.031, 1.067, 0.437),
    },
    "quarter_point_loads": {
        (1.0, 1.0): (1.038, 1.040, 0.431),
        (1.0, 0.5): (1.039, 1.148, 0.292),
        (0.5, 1.0): (0.922, 0.960, 0.404),
        (0.5, 0.5): (0.922, 0.945, 0.237),
    },
}


def _cantilever(kind, warp, level):
    """C1 and C2 of I.1.4 for a tip load and an even load."""
    if warp > 4.0 * (1.0 + EPS) or abs(level) > 4.0 * (1.0 + EPS):
        raise outside(CALC_ID, "the cantilever formulas hold for κ_wt ≤ 4 and |ζ_g| ≤ 4.", "Use tables I.3 and I.4.")
    if kind == "cantilever_tip_load":
        first = 2.56 + 4.675 * warp - 2.62 * warp**2 + 0.5 * warp**3 if warp <= 2.0 else 5.55
        if level >= 0.0:
            second = 1.255 + 1.566 * warp - 0.931 * warp**2 + 0.245 * warp**3 - 0.024 * warp**4
        else:
            second = 0.192 + 0.585 * warp - 0.054 * warp**2 - (0.032 + 0.102 * warp - 0.013 * warp**2) * level
    else:
        first = 4.11 + 11.2 * warp - 5.65 * warp**2 + 0.975 * warp**3 if warp <= 2.0 else 12.0
        if level >= 0.0:
            second = 1.661 + 1.068 * warp - 0.609 * warp**2 + 0.153 * warp**3 - 0.014 * warp**4
        else:
            second = 0.535 + 0.426 * warp - 0.029 * warp**2 - (0.061 + 0.074 * warp - 0.0085 * warp**2) * level
    return first, second


def _formula(v, ctx):
    kind, length = v["loading"], v["length"]
    out_of_plane = 1.0 if v["ends_in_plan"] == "free" else 0.5
    warping = 1.0 if v["ends_warping"] == "free" else 0.5
    if kind.startswith("cantilever"):
        if v["ends_in_plan"] == "fixed" or v["ends_warping"] == "fixed":
            raise bad("The end choices are for beams on two supports.", "Leave them out for a cantilever.")
        out_of_plane = warping = 2.0
    twist = SHEAR * v["torsion_constant"]
    warp = pi / (warping * length) * sqrt(YOUNG * v["warping_constant"] / twist)
    level = pi * v["load_height"] / (out_of_plane * length) * sqrt(YOUNG * v["inertia_minor"] / twist)
    if kind in SPAN:
        low, high, second = SPAN[kind][out_of_plane, warping]
        first = min(high, low + (high - low) * warp)
    elif kind.startswith("cantilever"):
        first, second = _cantilever(kind, warp, level)
    elif kind == "end_moments":
        if v["load_height"] != 0.0:
            raise bad("End moments have no height of load.", "Leave load_height out.")
        if out_of_plane != 1.0 or warping != 1.0:
            raise outside(CALC_ID, "the formula for end moments needs free ends.", "Set both end choices to free.")
        ratio = need(v, "moment_ratio", "Loading by end moments")
        first, second = (0.310 + 0.428 * ratio + 0.262 * ratio**2) ** -0.5, 0.0
    else:
        if out_of_plane != 1.0:
            raise outside(CALC_ID, "the formula for any diagram needs ends free in plan.", "Set ends_in_plan to free.")
        why = "Loading any_diagram"
        top = need(v, "largest_moment", why)
        spots = [abs(need(v, name, why)) for name in ("moment_quarter", "moment_middle", "moment_three_quarters")]
        if max(spots) > top * (1.0 + EPS) or max(spots) <= 0.0:
            raise bad("The largest moment does not fit the other three.", "Enter it as a positive value.")
        first, second = min(2.5, 1.7 * top / sqrt(sum(m * m for m in spots))), 0.5
    shift = second * level
    relative = first / out_of_plane * (sqrt(1.0 + warp**2 + shift**2) - shift)
    basic = pi * sqrt(YOUNG * v["inertia_minor"] * twist) / length / 1.0e6
    return {
        "critical_moment": relative * basic,
        "relative_moment": relative,
        "moment_factor": first,
        "load_factor": second,
        "warping_parameter": warp,
        "height_parameter": level,
        "reference_moment": basic,
    }


def _moment(name, where, symbol):
    return Param(name, f"Moment {where}, with its sign.", unit="kN*m", symbol=symbol, required=False)


def _ends(name, description, symbol):
    return choice(name, description, "free", "fixed", default="free", default_reason="On the safe side.", symbol=symbol)


register(
    Calculation(
        id=CALC_ID,
        name="Elastic critical moment of aluminium beams (EN 1999-1-1 annex I)",
        version="1.0.0",
        summary=(
            "Elastic critical moment for sideways buckling of doubly symmetrical aluminium beams and channels by "
            "Eurocode 9 annex I, for common loads, end moments and cantilevers, with the height of the load."
        ),
        keywords=(
            "elastic critical moment aluminium annex I",
            "Mcr aluminum beam C1 C2 factors",
            "cantilever critical moment aluminium",
            "欧标铝合金 临界弯矩 C1 C2",
            "EN 1999 附录I 悬臂梁 临界弯矩",
        ),
        inputs=(
            choice(
                "loading",
                "Shape of the moment diagram. quarter_point_loads are two equal loads at the quarter points.",
                *SPAN,
                "end_moments",
                "any_diagram",
                "cantilever_tip_load",
                "cantilever_uniform_load",
            ),
            positive("length", "Length between points held sideways; for a cantilever its length.", "mm", "L"),
            positive("inertia_minor", "Second moment of area about the weak axis.", "mm**4", "I_z"),
            positive("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            load("warping_constant", "Warping constant.", "mm**6", "I_w"),
            Param(
                "load_height",
                "Height of the load above the shear centre; negative below it.",
                unit="mm",
                symbol="z_g",
                default=0.0,
                default_reason="Load at the shear centre.",
            ),
            _ends("ends_in_plan", "Whether both ends can turn in plan.", "k_z"),
            _ends("ends_warping", "Whether both ends can warp.", "k_w"),
            Param(
                "moment_ratio",
                "End moments: smaller over larger, positive if the beam bends to one side.",
                unit="1",
                symbol="ψ",
                hard_min=-1.0,
                hard_max=1.0,
                required=False,
            ),
            positive("largest_moment", "Any diagram: largest moment, positive.", "kN*m", "M_max", required=False),
            _moment("moment_quarter", "at a quarter of the length", "M_25"),
            _moment("moment_middle", "at the middle", "M_50"),
            _moment("moment_three_quarters", "at three quarters of the length", "M_75"),
        ),
        outputs=(
            Output("critical_moment", "Elastic critical moment at the largest moment.", "kN*m", "M_cr"),
            Output("relative_moment", "Relative critical moment.", "1", "μ_cr"),
            Output("moment_factor", "Factor for the moment diagram.", "1", "C_1"),
            Output("load_factor", "Factor for the height of the load.", "1", "C_2"),
            Output("warping_parameter", "Torsion parameter.", "1", "κ_wt", intermediate=True),
            Output("height_parameter", "Parameter of the height of the load.", "1", "ζ_g", intermediate=True),
            Output("reference_moment", "Reference moment.", "kN*m", "M_0", intermediate=True),
        ),
        formulas=(
            "M_0 = π·√(E·I_z·G·I_t)/L, M_cr = μ_cr·M_0",
            "κ_wt = π/(k_w·L)·√(E·I_w/(G·I_t)), ζ_g = π·z_g/(k_z·L)·√(E·I_z/(G·I_t))",
            "μ_cr = C_1/k_z·(√(1 + κ_wt² + (C_2·ζ_g)²) − C_2·ζ_g)",
            "k_z, k_w = 1 (free), 0.5 (fixed), 2 (cantilever)",
            "loads: C_1 = C_10 + (C_11 − C_10)·κ_wt ≤ C_11 from table I.2",
            "end moments: C_1 = 1/√(0.310 + 0.428·ψ + 0.262·ψ²)",
            "any diagram: C_1 = 1.7·M_max/√(M_25² + M_50² + M_75²) ≤ 2.5, C_2 = 0.5",
            "cantilevers: C_1 and C_2 from the polynomials in κ_wt of I.1.4",
        ),
        assumptions=(
            "E = 70000 MPa, G = 27000 MPa.",
            "The beam is held sideways and against twisting at both ends; a cantilever is fixed at its root and free "
            "at its tip.",
        ),
        limitations=(
            EN_NOTE,
            "For sections symmetrical about the axis of bending, loaded through the shear centre. Sections with one "
            "larger flange need the third factor of annex I.",
            "C_2 = 0.5 for any diagram is an approximation for transverse loads.",
            "Annex I is informative: the national annex may point to another source.",
        ),
        sources=(
            en1999(
                "annex I, I.1.1 to I.1.4, tables I.2 to I.4", "Critical moment, moment factors and cantilever factors."
            ),
        ),
        related=("mechanical/A-3102", "mechanical/A-3003", "mechanical/G-3301"),
        formula=_formula,
    )
)
