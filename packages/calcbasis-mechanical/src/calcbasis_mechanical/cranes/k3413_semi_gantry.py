"""mechanical/K-3413 — frame of a semi-gantry crane with one leg."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3413"


def _formula(v, ctx):
    span, high, place = v["span"], v["leg_height"], v["trolley_position"]
    if place > span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley is beyond the leg.",
            hint="trolley_position runs from the runway side and ends at the span.",
        )
    rest = span - place
    load, weight, push = v["trolley_load"], v["girder_weight"], v["side_force"]
    plain = load * rest / span + weight * span / 2.0
    total = load + weight * span + v["leg_weight"]
    free = plain * place - weight * place**2 / 2.0
    upper = plain - push * high / span
    out = {
        "runway_reaction": upper,
        "leg_reaction": total - upper,
        "load_moment": free - push * high * place / span,
        "corner_moment": -push * high,
    }
    if v["inertia_ratio"] is not None:
        spread = load * place * rest * (span + place) / (2.0 * span) + weight * span**3 / 8.0
        thrust = spread / (high * (span + v["inertia_ratio"] * high))
        side = plain - thrust * high / span
        out |= {
            "thrust": thrust,
            "runway_push": thrust - push,
            "runway_reaction_held": side,
            "leg_reaction_held": total - side,
            "load_moment_held": free - thrust * high * place / span,
            "corner_moment_held": -thrust * high,
        }
    if upper < 0.0:
        ctx.warn("lifts_off", "The girder lifts off the runway rail. The side force is too large for this load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Frame of a semi-gantry crane",
        version="1.0.0",
        summary="Rail loads, girder moment and corner moment of a semi-gantry crane with one leg, for wheels that can slide sideways on the runway rail and for wheels that are held there.",
        keywords=(
            "semi-gantry crane leg frame",
            "single leg gantry crane",
            "half portal crane corner moment",
            "半门式起重机 支腿 内力",
            "半门式起重机 轨道 水平推力",
            "单侧支腿 门架 弯矩",
        ),
        inputs=(
            positive("span", "Span from the runway rail to the leg.", "m", "L"),
            positive("leg_height", "Height from the foot of the leg to the axis of the girder.", "m", "h"),
            positive("trolley_load", "Trolley with load.", "kN", "P"),
            Param("trolley_position", "Trolley from the runway rail.", unit="m", symbol="a", hard_min=0.0),
            optional_zero("girder_weight", "Weight of the girder per metre.", "kN/m", "w", "left out"),
            optional_zero("leg_weight", "Weight of the leg.", "kN", "G_L", "left out"),
            Param(
                "side_force",
                "Force along the girder from trolley braking or wind, positive toward the leg.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="no side force",
            ),
            positive(
                "inertia_ratio",
                "Second moment of area of the girder over that of the leg. Give it for wheels that are held sideways.",
                "1",
                "k_I",
                required=False,
            ),
        ),
        outputs=(
            Output("runway_reaction", "Load on the runway rail, wheels free to slide.", "kN", "V_A"),
            Output("leg_reaction", "Load on the ground rail, wheels free to slide.", "kN", "V_B"),
            Output("load_moment", "Girder moment under the trolley, wheels free to slide.", "kN*m", "M_P"),
            Output(
                "corner_moment",
                "Moment at the corner, wheels free to slide. Negative: tension on the outside.",
                "kN*m",
                "M_C",
            ),
            Output("thrust", "Inward push on the foot of the leg, wheels held.", "kN", "T"),
            Output("runway_push", "Push of the runway rail on the crane toward the leg, wheels held.", "kN", "T_A"),
            Output("runway_reaction_held", "Load on the runway rail, wheels held.", "kN", "V_Ah"),
            Output("leg_reaction_held", "Load on the ground rail, wheels held.", "kN", "V_Bh"),
            Output("load_moment_held", "Girder moment under the trolley, wheels held.", "kN*m", "M_Ph"),
            Output("corner_moment_held", "Moment at the corner, wheels held.", "kN*m", "M_Ch"),
        ),
        formulas=(
            "b = L − a, V_0 = P·b/L + w·L/2, M_0 = V_0·a − w·a²/2",
            "V_A = V_0 − F·h/L, V_B = P + w·L + G_L − V_A",
            "M_P = M_0 − F·h·a/L, M_C = −F·h",
            "T = [P·a·b·(L + a)/(2·L) + w·L³/8]/[h·(L + k_I·h)], T_A = T − F",
            "V_Ah = V_0 − T·h/L, V_Bh = P + w·L + G_L − V_Ah",
            "M_Ph = M_0 − T·h·a/L, M_Ch = −T·h",
        ),
        assumptions=(
            "Girder and leg meet in a stiff corner. The foot of the leg turns freely on its rail but does not slide.",
            "Free wheels carry no force along the girder. Then the whole side force goes to the foot of the leg.",
            "Only bending counts for the held case, and the rails do not move.",
        ),
        limitations=(
            "Real wheels lie between the two cases, because flange play and friction hold them in part. Design for the worse result of each part.",
            "Forces along the rails and the moment across the leg plane are not included.",
            "Move the trolley to find the largest moment. With side force, check both directions.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3402",
            "mechanical/K-3410",
            "mechanical/K-3004",
            "mechanical/K-3305",
        ),
        formula=_formula,
    )
)
