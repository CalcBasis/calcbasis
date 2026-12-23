"""mechanical/G-7621 — moment, torque and bearing reactions of a single curved girder, by statics, with the M/R method for comparison."""

from __future__ import annotations

from math import cos, degrees, pi, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7621"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_OWN = Source(
    title="CalcBasis derivation: curved girder on two torsionally fixed ends",
    publisher="CalcBasis",
    url="https://calcbasis.com",
    license_status="own_derivation",
    note="Equilibrium of a circular arc with angle θ from mid-span: dV/dθ = −q·R, dM/dθ = R·V + T, "
    "dT/dθ = −(M + m·R), with M = 0 at θ = ±α. The structure is statically determinate for this symmetric loading, so no stiffness is needed.",
)


def _formula(v, ctx):
    radius, span = v["radius"], v["arc_length"]
    alpha = span / (2.0 * radius)
    if alpha > pi / 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the girder turns by more than 90 degrees. No result is returned.",
            hint="Use a spatial frame model for such a tight curve.",
        )
    q, p = v["line_load"], v["point_load"]
    if q == 0.0 and p == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no load. No result is returned.",
            hint="Enter line_load, point_load or both.",
        )
    m, t0 = q * v["line_eccentricity"], p * v["point_eccentricity"]
    # line load, then point load at mid-span
    moment = (q * radius**2 + m * radius) * (1.0 / cos(alpha) - 1.0) + 0.5 * (p * radius + t0) * tan(alpha)
    torque = (q * radius**2 + m * radius) * tan(alpha) - q * radius**2 * alpha
    torque += 0.5 * (p * radius + t0) / cos(alpha) - 0.5 * p * radius
    straight = q * span**2 / 8.0 + p * span / 4.0
    approximate = q * span**3 / (24.0 * radius) + p * span**2 / (16.0 * radius) + 0.5 * (m * span + t0)
    reaction = 0.5 * (q * span + p)
    out = {
        "moment": moment,
        "torque": torque,
        "reaction": reaction,
        "straight_moment": straight,
        "approximate_torque": approximate,
        "central_angle": degrees(2.0 * alpha),
    }
    if v["bearing_spacing"] is not None:
        couple = torque / v["bearing_spacing"]
        out["outer_bearing"], out["inner_bearing"] = 0.5 * reaction + couple, 0.5 * reaction - couple
        if min(out["outer_bearing"], out["inner_bearing"]) < 0.0:
            ctx.warn(
                "uplift", "One bearing lifts off under this load: hold it down or place the bearings further apart."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved single girder: moment, torque and bearing reactions by statics, with the M/R method",
        version="1.0.0",
        summary="Largest bending moment, end torque and reactions of the inner and outer bearing of one curved box or tub girder with torsionally fixed ends, under a line load and a load at mid-span, exact and by the M/R approximation.",
        keywords=(
            "curved box girder torque M/R method",
            "horizontally curved girder bending and torsion",
            "curved beam in plan simply supported torsion fixed",
            "bearing uplift curved bridge",
            "ramp bridge single tub girder torsion",
            "曲线箱梁 扭矩 M/R 法",
            "弯梁桥 单箱 支座反力 脱空",
            "平面曲梁 弯扭 静力",
        ),
        inputs=(
            Param("radius", "Radius of the girder axis.", unit="m", symbol="R", **_POS),
            Param("arc_length", "Span along the arc.", unit="m", symbol="L", **_POS),
            Param("line_load", "Uniform load per length of arc.", unit="kN/m", symbol="q", hard_min=0.0),
            Param(
                "line_eccentricity",
                "Offset of the line load from the girder axis, positive outwards.",
                unit="m",
                symbol="e_q",
                default=0.0,
                default_reason="Load on the girder axis.",
            ),
            Param(
                "point_load",
                "Load at mid-span.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="No point load.",
                hard_min=0.0,
            ),
            Param(
                "point_eccentricity",
                "Offset of that load, positive outwards.",
                unit="m",
                symbol="e_P",
                default=0.0,
                default_reason="Load on the girder axis.",
            ),
            Param(
                "bearing_spacing",
                "Distance between the two bearings at each end.",
                unit="m",
                symbol="s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("moment", "Bending moment at mid-span.", "kN*m", "M_max"),
            Output("torque", "Torque at each end, positive when it loads the outer bearing.", "kN*m", "T_end"),
            Output("reaction", "Vertical reaction at each end.", "kN", "R_v"),
            Output("outer_bearing", "Reaction of the outer bearing.", "kN", "R_o"),
            Output("inner_bearing", "Reaction of the inner bearing. Negative: uplift.", "kN", "R_i"),
            Output(
                "straight_moment", "Moment of a straight girder of the same length.", "kN*m", "M_0", intermediate=True
            ),
            Output("approximate_torque", "End torque by the M/R method.", "kN*m", "T_MR", intermediate=True),
            Output("central_angle", "Angle between the two ends.", "deg", "2α", intermediate=True),
        ),
        formulas=(
            "α = L/(2R), m = q·e_q, T_0 = P·e_P",
            "M_max = (q·R² + m·R)·(1/cos α − 1) + (P·R + T_0)·tan α/2",
            "T_end = (q·R² + m·R)·tan α − q·R²·α + (P·R + T_0)/(2·cos α) − P·R/2",
            "R_v = (q·L + P)/2",
            "R_o = R_v/2 + T_end/s, R_i = R_v/2 − T_end/s",
            "M_0 = q·L²/8 + P·L/4",
            "T_MR = q·L³/(24R) + P·L²/(16R) + (m·L + T_0)/2",
        ),
        assumptions=(
            "The ends are simply supported in bending and fixed against twist by two bearings, set at right angles to the girder.",
            "The bearings of each end lie at the same distance from the girder axis.",
            "The line load is given per length of the girder axis.",
        ),
        limitations=(
            "One span only. Continuous and multi-girder bridges need a grid model. For I-girders use the V-load method, mechanical/G-7615.",
            "Warping, distortion and second-order effects are not included.",
            "Moving loads must be placed by hand. The load at mid-span does not give the largest reaction.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            _OWN,
            fhwa(
                "analysis",
                "4.7 (page 35)",
                "Names the M/R method of Tung and Fountain for curved box girders. The formulas here are derived from equilibrium.",
            ),
        ),
        related=(
            "mechanical/G-7615",
            "mechanical/G-7617",
            "mechanical/G-7618",
        ),
        formula=_formula,
    )
)
