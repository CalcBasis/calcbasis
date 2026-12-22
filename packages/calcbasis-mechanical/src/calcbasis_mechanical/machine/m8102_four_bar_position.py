"""mechanical/M-8102 — four-bar linkage: Grashof condition, position, transmission angle, swing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._linkage import ASSEMBLY, CRANK_ANGLE, FOUR_BAR, FOUR_BARS, POINT, bars, crank_limits, solve, turns, wrap

CALC_ID = "mechanical/M-8102"


def _transmission(b: float, c: float, reach: float) -> float:
    angle = math.degrees(math.acos(min(1.0, max(-1.0, (b**2 + c**2 - reach**2) / (2.0 * b * c)))))
    return min(angle, 180.0 - angle)


def _formula(v, ctx):
    a, b, c, d = bars(v)
    phi, theta, psi = solve(CALC_ID, v)
    ordered = sorted((a, b, c, d))
    margin = ordered[1] + ordered[2] - ordered[0] - ordered[3]
    reach = math.hypot(d - a * math.cos(phi), a * math.sin(phi))
    result = {
        "coupler_angle": wrap(theta),
        "output_angle": wrap(psi),
        "transmission_angle": _transmission(b, c, reach),
        "grashof_margin": 0.0 if abs(margin) < 1e-12 * ordered[3] else margin,
    }
    if v["point_distance"] is not None:
        at = theta + math.radians(v["point_angle"])
        result["point_x"] = a * math.cos(phi) + v["point_distance"] * math.cos(at)
        result["point_y"] = a * math.sin(phi) + v["point_distance"] * math.sin(at)
    if turns(a, b, c, d):
        ends = [abs(d - a), a + d]
        smallest = min(_transmission(b, c, e) for e in ends)
        result["smallest_transmission_angle"] = smallest
        if not turns(c, b, a, d):
            inner = math.acos(min(1.0, max(-1.0, (c**2 + d**2 - (b - a) ** 2) / (2.0 * c * d))))
            outer = math.acos(min(1.0, max(-1.0, (c**2 + d**2 - (b + a) ** 2) / (2.0 * c * d))))
            result["swing"] = math.degrees(outer - inner)
        if smallest < 40.0:
            ctx.warn(
                "small_transmission_angle",
                f"The transmission angle falls to {smallest:.3g}° in one turn. Below about 40° the linkage pushes on its pins more "
                "than it moves the output.",
            )
    else:
        low, high = crank_limits(a, b, c, d)
        result["smallest_crank_angle"], result["largest_crank_angle"] = math.degrees(low), math.degrees(high)
        ctx.warn("crank_does_not_turn", "This crank only swings. At the ends of its swing the linkage locks.")
    if abs(margin) < 1e-9 * ordered[3]:
        ctx.warn(
            "change_point",
            "All bars can fall into one line. There the linkage can flip from one assembly to the other.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Four-bar linkage: position, Grashof condition and transmission angle",
        version="1.0.0",
        summary=(
            "Angles of coupler and output arm for a crank angle, Grashof condition, smallest transmission angle, swing of the rocker "
            "and a point of the coupler curve."
        ),
        keywords=(
            "four-bar linkage",
            "Grashof",
            "transmission angle",
            "crank rocker",
            "coupler curve",
            "四杆机构",
            "曲柄摇杆",
            "传动角",
            "死点",
        ),
        inputs=(*FOUR_BARS, CRANK_ANGLE, ASSEMBLY, *POINT),
        outputs=(
            Output("coupler_angle", "Angle of the coupler from the line of the fixed pivots.", "deg", "θ"),
            Output("output_angle", "Angle of the output arm from the same line.", "deg", "ψ"),
            Output("transmission_angle", "Acute angle between coupler and output arm.", "deg", "μ"),
            Output(
                "smallest_transmission_angle", "Smallest transmission angle in one turn of the crank.", "deg", "μ_min"
            ),
            Output("swing", "Swing of the output arm between its ends, if it does not turn round.", "deg", "ψ_h"),
            Output("grashof_margin", "Grashof condition: positive where at least one bar can turn round.", "mm", "Δ_G"),
            Output("smallest_crank_angle", "Start of the range of a crank that only swings.", "deg", "φ_min"),
            Output("largest_crank_angle", "End of that range.", "deg", "φ_max"),
            Output("point_x", "Coupler point along the line of the pivots, from the crank pivot.", "mm", "x_P"),
            Output("point_y", "Coupler point square to that line.", "mm", "y_P"),
        ),
        formulas=(
            "f² = a² + d² − 2·a·d·cos φ",
            "cos μ_0 = (b² + c² − f²)/(2·b·c), μ = min(μ_0, 180° − μ_0)",
            "θ_0 = arctan(−a·sin φ/(d − a·cos φ))",
            "θ = θ_0 ± arccos((b² + f² − c²)/(2·b·f)), + for open, − for crossed",
            "tan ψ = (a·sin φ + b·sin θ)/(a·cos φ + b·cos θ − d)",
            "Δ_G = (sum of the two middle lengths) − (shortest + longest)",
            "crank turns round: |d − a| ≥ |b − c| and a + d ≤ b + c",
            "μ_min at f = |d − a| or f = a + d",
            "ψ_h = arccos((c² + d² − (b + a)²)/(2·c·d)) − arccos((c² + d² − (b − a)²)/(2·c·d))",
            "crank that swings: cos φ_min = (a² + d² − (b − c)²)/(2·a·d)",
            "crank that swings: cos φ_max = (a² + d² − (b + c)²)/(2·a·d)",
            "x_P = a·cos φ + p·cos(θ + δ), y_P = a·sin φ + p·sin(θ + δ)",
        ),
        assumptions=("Rigid bars in one plane and pins without play.",),
        limitations=("A linkage cannot move from the open to the crossed position without being taken apart.",),
        sources=(FOUR_BAR,),
        related=("mechanical/M-8103", "mechanical/M-8106", "mechanical/M-8101"),
        formula=_formula,
    )
)
