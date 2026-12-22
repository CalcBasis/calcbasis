"""mechanical/G-9208 — steel lintel over a masonry opening with a triangular or full wall load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Simply supported beam with a uniform load and a symmetric triangular load (statics and beam theory)",
    license_status="own_derivation",
    note="Triangle with peak p at midspan: reaction p·L/4, moment p·L²/12, deflection p·L⁴/(120·E·I). Uniform load w: "
    "w·L/2, w·L²/8, 5·w·L⁴/(384·E·I). The load angle and the choice of arching are inputs, not code values.",
)


def _formula(v, ctx):
    opening, bearing = v["clear_opening"], v["bearing_length"]
    span = opening + bearing  # between the centres of the bearings
    pressure = v["masonry_unit_weight"] * 1e-6 * v["supported_thickness"]  # N/mm of lintel per mm of wall height
    height, uniform = v["masonry_height"], v["other_uniform_load"]

    peak, top = 0.0, 0.0
    if v["arching"] == "yes":
        if v["load_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a triangular load needs load_angle.",
                hint="Slope of the sides of the load triangle from the horizontal, from your masonry code.",
            )
        top = 0.5 * span * math.tan(math.radians(v["load_angle"]))
    if top and height >= top * (1.0 - 1e-9):
        peak = pressure * top
    else:
        uniform += pressure * height
        if top:
            ctx.warn(
                "wall_below_triangle",
                f"The wall above the lintel is lower than the load triangle ({top:.0f} mm), so its full weight is used.",
            )

    stiffness = v["elastic_modulus"] * v["second_moment"]
    reaction = 0.5 * uniform * span + 0.25 * peak * span
    moment = uniform * span**2 / 8.0 + peak * span**2 / 12.0
    deflection = 5.0 * uniform * span**4 / (384.0 * stiffness) + peak * span**4 / (120.0 * stiffness)
    stress = moment / v["section_modulus"]
    out = {
        "bending_stress": stress,
        "deflection": deflection,
        "span_over_deflection": span / deflection if deflection else 0.0,
        "bearing_pressure": reaction / (bearing * v["bearing_width"]),
        "reaction": reaction / 1e3,
        "bending_moment": moment / 1e6,
        "span": span,
        "peak_wall_load": peak,
        "uniform_load": uniform,
        "triangle_height": top,
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = stress / v["allowable_stress"]
        if stress > v["allowable_stress"]:
            ctx.warn("stress_exceeded", "The bending stress is above the allowable stress.")
    return out


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Steel lintel over a masonry opening",
        version="1.0.0",
        summary=(
            "Bending stress, deflection and bearing pressure of a loose steel lintel, such as an angle or a channel, that "
            "carries masonry over a door or window. The wall load is the triangle left by arching or the full wall height, "
            "plus any uniform load from a floor and the lintel itself."
        ),
        keywords=(
            "loose steel lintel",
            "angle lintel brick",
            "masonry lintel triangular load",
            "lintel over door opening",
            "relieving angle opening",
            "钢过梁",
            "角钢过梁 砌体",
            "门窗洞口 过梁 三角形荷载",
        ),
        inputs=(
            _mm("clear_opening", "Clear width of the opening.", "L_n"),
            _mm("bearing_length", "Bearing length at each end.", "b"),
            _mm("bearing_width", "Width of the lintel leg that sits on the masonry.", "c"),
            _mm("supported_thickness", "Thickness of the masonry that this lintel carries.", "t"),
            _mm("masonry_height", "Height of masonry above the lintel.", "H"),
            Param("masonry_unit_weight", "Unit weight of the masonry.", unit="kN/m^3", symbol="γ", **_POS),
            Param(
                "arching",
                "Yes when the masonry can arch over the opening: enough wall beside and above it, and no movement joint at "
                "the opening. No puts the full wall height on the lintel.",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "load_angle",
                "Slope of the sides of the load triangle from the horizontal, from your masonry code. Needed with arching.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=20.0,
                hard_max=75.0,
            ),
            Param("second_moment", "Second moment of area about the horizontal axis.", unit="mm^4", symbol="I", **_POS),
            Param("section_modulus", "Smallest section modulus about the same axis.", unit="mm^3", symbol="Z", **_POS),
            Param(
                "other_uniform_load",
                "Other uniform load over the span, such as the lintel weight and a floor within the triangle.",
                unit="kN/m",
                symbol="w_o",
                default=0.0,
                default_reason="No floor load; the weight of the lintel is small.",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the lintel.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Value for structural steel in AISC 360-16.",
                **_POS,
            ),
            Param(
                "allowable_stress",
                "Allowable bending stress for the loads entered, with lateral buckling and torsion in mind.",
                unit="MPa",
                symbol="σ_a",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("bending_stress", "Bending stress at midspan.", "MPa", "σ"),
            Output("utilization", "Bending stress over the allowable stress.", "1", "U"),
            Output("deflection", "Deflection at midspan.", "mm", "δ"),
            Output("span_over_deflection", "Span divided by the deflection.", "1", "L/δ"),
            Output("bearing_pressure", "Average pressure on the masonry at each end.", "MPa", "f_b"),
            Output("reaction", "Reaction at each end.", "kN", "R"),
            Output("bending_moment", "Moment at midspan.", "kN*m", "M", intermediate=True),
            Output("span", "Span between the centres of the bearings.", "mm", "L", intermediate=True),
            Output("peak_wall_load", "Peak of the triangular load.", "kN/m", "p", intermediate=True),
            Output(
                "uniform_load", "Uniform load, with the wall when it does not arch.", "kN/m", "w", intermediate=True
            ),
            Output("triangle_height", "Height of the load triangle; 0 without arching.", "mm", "h", intermediate=True),
        ),
        formulas=(
            "L = L_n + b",
            "h = (L/2)·tan θ, p = γ·t·h with arching and H ≥ h",
            "w = w_o + γ·t·H without arching",
            "M = w·L²/8 + p·L²/12",
            "R = w·L/2 + p·L/4",
            "δ = 5·w·L⁴/(384·E·I) + p·L⁴/(120·E·I)",
            "σ = M/Z, f_b = R/(b·c)",
        ),
        assumptions=(
            "The lintel is simply supported at the centres of its bearings, and the load triangle spans between them.",
            "The bearing pressure is uniform over the bearing length.",
        ),
        limitations=(
            "Torsion from masonry that sits off the shear centre, and unsymmetric bending of an angle, are not included.",
            "Point loads and floor loads that enter the wall above the triangle need their own check.",
            "Whether the wall can arch, the load angle, and deflection and bearing limits come from your masonry code.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-3401", "mechanical/G-1204"),
        formula=_formula,
    )
)
