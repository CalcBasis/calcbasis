"""mechanical/J-8112 — truss chord moments and buckling length by the simplified method (US, TPI 1-1985)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TPI_SCOPE, missing, scope_error, tpi1985

CALC_ID = "mechanical/J-8112"


_POINT = {"triangular": (0.90, 0.85), "monopitch": (0.90, 0.90, 0.90, 0.85, 0.85)}  # from two panels on


def _factor(chord: str, panels: int, cotangent: float) -> float:
    """Q between the panel points, Tables 3.1 to 3.4."""
    if chord == "bottom":
        return 1.0
    if chord == "flat":
        return (0.95, 0.90, 0.85)[min(panels, 3) - 1]
    first = 1.0 if chord == "monopitch" else 0.90
    if panels == 1:
        return first
    if chord == "monopitch":
        if panels == 2:
            return 0.90
        short = panels <= 4
    else:
        short = panels == 2
    return max(0.74, 0.58 * cotangent**0.23 if short else 0.53 * cotangent**0.36)


def _formula(v, ctx):
    chord, panels, load = v["chord"], int(v["panels"]), v["load"]
    most = {"triangular": 3, "monopitch": 6}.get(chord, 12)
    if panels > most:
        raise scope_error(CALC_ID, f"the table ends at {most} panels.", "Use a frame analysis of the truss.")
    heeled = chord in _POINT
    if heeled and v["chord_angle"] is None:
        raise missing(CALC_ID, "this chord needs the angle between the chords.", "Give chord_angle.")
    cotangent = 1.0 / math.tan(math.radians(v["chord_angle"])) if heeled else 1.0
    own = v["panel_length"]
    beyond = max(0.0, v["scarf"] - v["bearing"]) if heeled else 0.0
    factor = _factor(chord, panels, cotangent)
    out = {}
    if panels == 1:
        length = own + beyond
    else:
        other = v["neighbour_length"]
        if other is None:
            raise missing(CALC_ID, "a chord over several panels needs the next one.", "Give neighbour_length.")

        def longest(extra: float) -> float:
            a = own + (extra if v["heel_panel"] == "this" else 0.0)
            b = other + (extra if v["heel_panel"] == "neighbour" else 0.0)
            return max(0.9 * a, 0.5 * (a + b), 0.9 * b)

        length = longest((0.5 if panels == 2 else 0.33) * beyond)
        if heeled:
            at_point = longest(max(0.0, v["scarf"] - 0.6096))
            share = _POINT[chord][panels - 2]
            out |= {
                "point_factor": share,
                "point_length": at_point,
                "point_moment": load * (share * at_point) ** 2 / 8.0,
            }
    if chord == "bottom":
        buckling = own
    else:
        slope = v["slope"] if v["slope"] is not None else (v["chord_angle"] if heeled else 0.0)
        buckling = factor * length / math.cos(math.radians(slope))
    if v["depth"] is not None:
        out["slenderness"] = 1000.0 * buckling / v["depth"]
        if out["slenderness"] > 50.0 * (1.0 + 1e-9):
            ctx.warn("too_slender", "A member in compression may not pass a ratio of 50.")
    return {
        "mid_moment": load * (factor * length) ** 2 / 8.0,
        "buckling_length": buckling,
        "mid_factor": factor,
        "mid_length": length,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss chord moments and buckling length by the simplified method (US, TPI 1-1985)",
        version="1.0.0",
        summary="Moments at and between the panel points of a continuous truss chord under a uniform load, and its buckling length in the plane of the truss, by the simplified American method of 1985.",
        keywords=(
            "chord",
            "panel point moment",
            "mid-panel moment",
            "effective buckling length",
            "Q factor",
            "triangular truss",
            "monopitch truss",
            "弦杆弯矩",
            "节间弯矩",
            "屈曲长度",
            "三角形桁架",
            "timber",
            "木结构",
            "TPI 1-1985",
            "truss plate",
        ),
        inputs=(
            Param(
                "chord",
                "triangular: top chord of a triangular or scissor truss from the heel to the ridge. monopitch: top chord of a monopitch truss. flat: continuous top chord that does not reach a heel joint. bottom: bottom chord.",
                kind="choice",
                choices=("triangular", "monopitch", "flat", "bottom"),
            ),
            Param(
                "panels",
                "Number of panels of the continuous chord.",
                symbol="n_p",
                hard_min=1.0,
                whole=True,
                hard_max=12.0,
            ),
            Param(
                "load",
                "Uniform load on the chord for each metre of plan length.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_length",
                "Plan length of the panel in question.",
                unit="m",
                symbol="L_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "neighbour_length",
                "Plan length of the longer panel next to it. Needed from two panels on.",
                unit="m",
                symbol="L_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chord_angle",
                "Angle between top and bottom chord, for a triangular or monopitch truss.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "slope",
                "Angle of the chord to the level. Without it the angle between the chords is taken, or 0.",
                unit="deg",
                symbol="θ_h",
                required=False,
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "heel_panel",
                "Which of the two panels ends at the heel joint.",
                kind="choice",
                choices=("neither", "this", "neighbour"),
                required=False,
                default="neither",
                default_reason="a panel in the middle",
            ),
            Param(
                "scarf",
                "Plan length of the heel joint, from the end of the cut to where the centre lines of the chords meet the first panel.",
                unit="m",
                symbol="S_t",
                required=False,
                default=0.0,
                default_reason="no heel joint next to the panel",
                hard_min=0.0,
            ),
            Param(
                "bearing",
                "Width of the support.",
                unit="m",
                symbol="B",
                required=False,
                default=0.0,
                default_reason="no heel joint next to the panel",
                hard_min=0.0,
            ),
            Param(
                "depth",
                "Depth of the chord in the plane of the truss, for the slenderness ratio.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("mid_moment", "Moment between the panel points.", "kN*m", "M_m"),
            Output("point_moment", "Moment at the panel point.", "kN*m", "M_p"),
            Output("buckling_length", "Buckling length in the plane of the truss.", "m", "L_e"),
            Output("slenderness", "Buckling length over depth. At most 50.", "1", "λ"),
            Output("mid_factor", "Factor between the panel points.", "1", "Q_m"),
            Output("point_factor", "Factor at the panel point.", "1", "Q_p"),
            Output("mid_length", "Length for the moment between the panel points.", "m", "L_m"),
            Output("point_length", "Length for the moment at the panel point.", "m", "L_p"),
        ),
        formulas=(
            "M = w·(Q·L)²/8",
            "Q_m = 0.58·(cot θ)^0.23 or 0.53·(cot θ)^0.36, not less than 0.74",
            "L = max(0.9·L_i, (L_i + L_a)/2, 0.9·L_a), with the part of the heel in the end panel",
            "L_e = Q_m·L_m/cos θ_h",
        ),
        assumptions=(
            "The chord is straight and continuous over the webs and carries a uniform load.",
            "For the moment at the panel point, only the part of the heel joint beyond 24 inch lengthens the end panel.",
            "For the moment between the points, the end panel grows by 0.5 (two panels) or 0.33 (more panels) of the heel joint beyond the support.",
            "The bottom chord takes its panel length as its buckling length.",
        ),
        limitations=(
            TPI_SCOPE,
            "The method fits usual trusses only. Use a frame analysis for unusual shapes and loads.",
            "Tables 3.1 to 3.4 give no moment at the panel points of a flat or a bottom chord.",
            "Buckling out of the plane follows the distance of the purlins and needs its own check, unless sheathing holds the chord.",
        ),
        sources=(
            tpi1985("3.3, Tables 3.1 to 3.4, Figure 2", "Factors and lengths for the moments."),
            tpi1985("3.3.6, 3.4.13, Figure 3", "Buckling length and largest slenderness."),
        ),
        related=(
            "mechanical/J-7508",
            "mechanical/J-8113",
            "mechanical/J-6704",
        ),
        formula=_formula,
    )
)
