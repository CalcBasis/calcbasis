"""mechanical/K-5209 — steel beams and brackets below a climbing tower crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5209"


def _formula(v, ctx):
    span, first, legs = v["span"], v["first_leg"], v["leg_distance"]
    if first + legs >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the legs do not fit between the supports.",
            hint="Lower first_leg or raise span.",
        )
    angle = math.radians(v["jib_angle"])
    across = v["moment"] * math.sin(angle) / (2.0 * legs)
    along = v["moment"] * math.cos(angle) / (2.0 * legs)
    one = v["vertical_load"] / 4.0 + across - along
    two = v["vertical_load"] / 4.0 + across + along
    least = v["vertical_load"] / 4.0 - across - along
    line = v["line_mass"] / 1000.0 * GRAVITY
    right = (one * first + two * (first + legs)) / span + line * span / 2.0
    left = one + two + line * span - right

    def moment(x):
        out = left * x - line * x * x / 2.0
        if x > first:
            out -= one * (x - first)
        if x > first + legs:
            out -= two * (x - first - legs)
        return out

    spots = [first, first + legs]
    if line > 0.0:
        spots += [
            x
            for x, lo, hi in (
                (left / line, 0.0, first),
                ((left - one) / line, first, first + legs),
                ((left - one - two) / line, first + legs, span),
            )
            if lo < x < hi
        ]
    most = max((moment(x) for x in spots), key=abs)
    bend = v["elastic_modulus"] * v["inertia"] * 0.01  # kN·m²
    middle = 5.0 * line * span**4 / 384.0
    for force, place in ((one, first), (two, first + legs)):
        near = min(place, span - place)
        middle += force * near * (3.0 * span**2 - 4.0 * near**2) / 48.0
    out = {
        "leg_most": two,
        "leg_other": one,
        "leg_least": least,
        "left_support": left,
        "right_support": right,
        "beam_moment": most,
        "beam_stress": abs(most) / v["section_modulus"] * 1000.0,
        "beam_deflection": middle / bend * 1000.0,
    }
    push = max(left, right)
    if v["bracket_lever"] is not None:
        out["bracket_moment"] = push * v["bracket_lever"]
        if v["bracket_height"] is not None:
            out["bracket_pull"] = out["bracket_moment"] / v["bracket_height"]
    if v["bearing_length"] is not None and v["bearing_width"] is not None:
        out["bearing_pressure"] = push * 1000.0 / (v["bearing_length"] * v["bearing_width"])
    if least < 0.0:
        ctx.warn("leg_lifts", "A leg of the tower pulls up. It must be held down on its beam.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Support beams of a climbing tower crane",
        version="1.0.0",
        summary="Forces from the four tower legs of a climbing crane on two steel beams in the building, with support forces, bending moment, stress and deflection of the beam and the pull at its bracket.",
        keywords=(
            "climbing tower crane support beams",
            "internal climbing crane steel beams in the building",
            "tower crane collar beam reaction",
            "bracket for climbing crane beam",
            "内爬式 塔机 支承 钢梁",
            "内爬 塔吊 下面 钢梁 强度",
            "内爬 塔机 牛腿 受力",
            "塔机 支承梁 弯矩 挠度",
        ),
        inputs=(
            positive("vertical_load", "Vertical load of the crane on this level.", "kN", "V"),
            optional_zero(
                "moment",
                "Moment of the tower that this level carries as vertical forces.",
                "kN*m",
                "M",
                "pairs of level forces at two floors carry it",
            ),
            Param(
                "jib_angle",
                "Angle of the moment to the beams. 0: along the beams. 90: all of it presses on one beam.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="moment along the beams",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("leg_distance", "Distance of the tower legs, also the distance of the two beams.", "m", "s"),
            positive("span", "Span of the beams.", "m", "l"),
            Param(
                "first_leg",
                "Distance of the first leg from the left support.",
                unit="m",
                symbol="a",
                required=True,
                hard_min=0.0,
            ),
            optional_zero("line_mass", "Mass of one beam for each metre.", "kg/m", "q", "own weight left out"),
            positive("inertia", "Second moment of area of one beam.", "cm**4", "I"),
            positive("section_modulus", "Section modulus of one beam.", "cm**3", "W"),
            positive(
                "bracket_lever", "Distance of the support force from the face of the wall.", "m", "c", required=False
            ),
            positive(
                "bracket_height",
                "Distance of the pull at the top from the push at the bottom of the bracket.",
                "m",
                "z",
                required=False,
            ),
            positive("bearing_length", "Length of the bearing along the beam.", "mm", "l_b", required=False),
            positive("bearing_width", "Width of the bearing.", "mm", "b_b", required=False),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("leg_most", "Largest leg force. It acts at the leg on the right.", "kN", "P_2"),
            Output("leg_other", "Other leg force on the same beam.", "kN", "P_1"),
            Output("leg_least", "Smallest leg force of the tower. Negative: it pulls up.", "kN", "P_m"),
            Output("left_support", "Force on the left support.", "kN", "A"),
            Output("right_support", "Force on the right support.", "kN", "B"),
            Output("beam_moment", "Largest bending moment of this beam.", "kN*m", "M_b"),
            Output("beam_stress", "Bending stress of this beam.", "MPa", "σ"),
            Output("beam_deflection", "Deflection at midspan.", "mm", "δ"),
            Output("bracket_moment", "Moment of the bracket at the wall.", "kN*m", "M_c"),
            Output("bracket_pull", "Pull at the top of the bracket.", "kN", "Z"),
            Output("bearing_pressure", "Pressure below the bearing.", "MPa", "p"),
        ),
        formulas=(
            "P_1 = V/4 + M·sin θ/(2·s) − M·cos θ/(2·s), P_2 = V/4 + M·sin θ/(2·s) + M·cos θ/(2·s)",
            "P_m = V/4 − M·sin θ/(2·s) − M·cos θ/(2·s)",
            "B = [P_1·a + P_2·(a + s)]/l + q·g·l/2, A = P_1 + P_2 + q·g·l − B",
            "M(x) = A·x − q·g·x²/2 − Σ P_i·(x − x_i), M_b = max |M(x)|, σ = M_b/W",
            "δ = Σ P_i·b_i·(3·l² − 4·b_i²)/(48·E·I) + 5·q·g·l⁴/(384·E·I), b_i = min(x_i, l − x_i)",
            "R = max(A, B), M_c = R·c, Z = M_c/z",
            "p = R/(l_b·b_b)",
        ),
        assumptions=(
            "The two beams rest freely on their supports.",
            "The foot frame of the tower is stiff and shares the vertical load evenly between the legs.",
            "The jib points to the side of the right leg, so that leg carries the most.",
        ),
        limitations=(
            "At most climbing cranes two frames in different floors carry the moment as level forces. Then enter only the vertical load here.",
            "Turn the jib through all directions and also check both ends of the beam.",
            "Side buckling of the beam, the web below the legs and the walls or floors of the building need their own checks.",
            "Include the lifting factor of the crane in the vertical load.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5208",
            "mechanical/K-5201",
            "mechanical/K-5207",
            "mechanical/K-5011",
        ),
        formula=_formula,
    )
)
