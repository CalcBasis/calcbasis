"""mechanical/R-7013 — Tendon profile: angles and balanced load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._prestress import (
    jgj369,
    signed,
    statics,
)

CALC_ID = "mechanical/R-7013"


def _formula(v, ctx):
    span, sag, force = v["span"], v["sag"] / 1e3, v["tendon_force"]
    left, right = v["left_eccentricity"] / 1e3, v["right_eccentricity"] / 1e3
    tilt = (right - left) / span
    place = v["distance"]
    if place is not None and place > span * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the section lies outside the span.", hint="distance is at most span."
        )
    if sag / span > 0.1:
        ctx.warn("steep_tendon", "The sag is more than a tenth of the span, so the small-angle formulas are rough.")
    result = {}

    def straight(run, rise):
        return math.hypot(run, rise)

    if v["profile"] == "parabola":
        first, last = 4.0 * sag / span + tilt, 4.0 * sag / span - tilt
        load = 8.0 * force * sag / span**2
        result.update({"balanced_load": load, "radius": span**2 / (8.0 * sag)})
        angle = 8.0 * sag / span

        def curve(slope):
            return (slope * math.sqrt(1.0 + slope**2) + math.asinh(slope)) / 2.0

        whole = span / (first + last) * (curve(first) + curve(last))
        depth = None if place is None else 4.0 * sag * place / span * (1.0 - place / span)
        middle = load * span**2 / 8.0
    else:
        share = v["bend_share"]
        if share is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a tendon with bends needs bend_share.",
                hint="Enter the distance from the support to the bend over the span.",
            )
        two = v["profile"] == "two_bends"
        if two and share >= 0.5:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: with two bends each one lies in its own half of the span.",
                hint="bend_share must be below 0.5.",
            )
        run = share * span
        rest = run if two else span - run
        first, last = sag / run + tilt, sag / rest - tilt
        angle = sag / run + sag / rest
        result["bend_force"] = force * sag / run if two else force * angle
        whole = straight(run, sag + tilt * run) + straight(rest, sag - tilt * rest)
        if two:
            whole += straight(span - 2.0 * run, tilt * (span - 2.0 * run))
        depth = None
        if place is not None:
            depth = sag * min(place / run, (span - place) / rest, 1.0)
        middle = force * sag * min(0.5 * span / run, 0.5 * span / rest, 1.0)
        load = None
    result.update(
        {
            "left_slope": 1e3 * first,
            "right_slope": 1e3 * last,
            "whole_angle": math.degrees(angle),
            "tendon_length": whole,
            "left_moment": -force * left,
            "right_moment": -force * right,
            "lift_moment": middle,
        }
    )
    if place is not None:
        result["eccentricity"] = 1e3 * (left + tilt * place + depth)
    if v["load"] is not None:
        if load is None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an even load can only be compared with a parabola.",
                hint="Leave load out, or choose the parabola.",
            )
        result["balanced_share"] = 100.0 * load / v["load"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tendon profile: angles and balanced load",
        version="1.0.0",
        summary="Load that a draped tendon puts on a beam, with end moments, angles, radius, length and the depth at any point, for a parabola and for tendons with one or two bends.",
        keywords=(
            "tendon profile",
            "load balancing",
            "equivalent load",
            "parabolic tendon",
            "draped tendon",
            "harped tendon",
            "预应力筋线形",
            "等效荷载",
            "荷载平衡法",
            "抛物线束形",
            "折线束",
        ),
        inputs=(
            Param(
                "profile",
                "parabola: one parabola over the span. one_bend: two straight parts. two_bends: three straight parts, with both bends at the same distance from the supports.",
                kind="choice",
                choices=("parabola", "one_bend", "two_bends"),
            ),
            positive("span", "Span of the beam, or the length of the parabola.", "m", "l"),
            positive(
                "sag",
                "Sag: depth of the tendon below the line between its two ends, at the middle of a parabola or at the bend.",
                "mm",
                "f",
            ),
            positive("tendon_force", "Force of the tendon after its losses.", "kN", "N_p"),
            signed(
                "left_eccentricity",
                "Distance of the tendon below the centroid at the left end. Above the centroid is negative.",
                "mm",
                "e_1",
                0.0,
                "the tendon ends at the centroid",
            ),
            signed(
                "right_eccentricity", "The same at the right end.", "mm", "e_2", 0.0, "the tendon ends at the centroid"
            ),
            Param(
                "bend_share",
                "Distance from the support to the bend over the span, for tendons with bends.",
                unit="1",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            not_negative(
                "distance", "Distance of a section from the left end, to get the eccentricity there.", "m", "x", False
            ),
            positive("load", "Even load on the beam, to compare with the balanced load.", "kN/m", "q", False),
        ),
        outputs=(
            Output("balanced_load", "Even upward load of the parabola.", "kN/m", "q_e"),
            Output("bend_force", "Upward force at the bend, or at each of two bends.", "kN", "F_e"),
            Output(
                "lift_moment",
                "Moment of these upward loads at midspan of a simple beam. It bends the beam up.",
                "kN*m",
                "M_e",
            ),
            Output(
                "left_moment",
                "Moment at the left end from the eccentricity, positive for tension at the bottom.",
                "kN*m",
                "M_1",
            ),
            Output("right_moment", "The same at the right end.", "kN*m", "M_2"),
            Output("left_slope", "Fall of the tendon at the left end.", "mm/m", "s_1"),
            Output("right_slope", "Fall of the tendon at the right end, seen from that end.", "mm/m", "s_2"),
            Output("whole_angle", "Angle by which the tendon turns over the span, for the friction loss.", "deg", "θ"),
            Output("radius", "Radius of the parabola.", "m", "r_c"),
            Output("tendon_length", "Length of the tendon.", "m", "L_t"),
            Output("eccentricity", "Distance of the tendon below the centroid at x.", "mm", "e_x"),
            Output("balanced_share", "Balanced load over your load.", "percent", "p_b"),
        ),
        formulas=(
            "Parabola: q_e = 8·N_p·f/l², r_c = l²/(8·f), θ = 8·f/l, M_e = q_e·l²/8",
            "One bend at α·l: F_e = N_p·θ, θ = f/(α·l) + f/((1 − α)·l)",
            "Two bends at α·l from each end: F_e = N_p·f/(α·l), θ = 2·f/(α·l)",
            "Bends: M_e = N_p·f·min(0.5/α, 0.5/α_r, 1), α_r = 1 − α for one bend and α for two",
            "s_1 = f_1 + (e_2 − e_1)/l, s_2 = f_2 − (e_2 − e_1)/l, f_1 and f_2 are the slopes against the line between the ends",
            "M_1 = −N_p·e_1, M_2 = −N_p·e_2",
            "Parabola: e_x = e_1 + (e_2 − e_1)·x/l + 4·f·x·(l − x)/l²",
            "Bends: e_x = e_1 + (e_2 − e_1)·x/l + f·min(x/(α·l), (l − x)/(α_r·l), 1)",
            "L_t is the length along the curve or the straight parts",
            "p_b = q_e/q",
        ),
        assumptions=(
            "The tendon is flat, so its force along the beam is N_p everywhere, and angles equal slopes.",
            "Friction is left out: the force is the same over the whole span.",
        ),
        limitations=(
            "Pure statics, so it holds for any code.",
            "The upward loads push on the concrete together with the end moments and the force N_p at both ends. Leave none of them out.",
            "Real tendons over inner supports are curved there too. Treat each part between inflection points as its own parabola.",
        ),
        sources=(
            statics,
            jgj369("Annex B", "Forms of tendons with bends."),
        ),
        related=(
            "mechanical/R-7003",
            "mechanical/R-7111",
            "mechanical/R-7201",
        ),
        formula=_formula,
    )
)
