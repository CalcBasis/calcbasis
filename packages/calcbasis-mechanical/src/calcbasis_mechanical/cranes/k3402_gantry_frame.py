"""mechanical/K-3402 — gantry crane frame in its own plane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3402"


def _formula(v, ctx):
    span, height = v["span"], v["leg_height"]
    rigid = v["legs"] == "two_rigid"
    if rigid and (v["girder_inertia"] is None or v["leg_inertia"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: two rigid legs need girder_inertia and leg_inertia.",
            hint="Enter both moments of inertia for bending in the plane of the frame.",
        )
    spacing = v["wheel_spacing"]
    place = v["trolley_position"] if v["trolley_position"] is not None else span / 2.0
    wheels = (place - spacing / 2.0, place + spacing / 2.0)
    if wheels[0] < -1e-9 * span or wheels[1] > span * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley must stand between the legs.",
            hint="Use the page on girders with overhangs for a trolley outside of the legs.",
        )
    ratio = v["girder_inertia"] / v["leg_inertia"] * height / span if rigid else 0.0
    number = 2.0 * ratio + 3.0
    wheel = v["trolley_load"] / 2.0
    weight, side = v["girder_weight"], v["side_force"]
    thrust = 0.0
    if rigid:
        thrust = sum(3.0 * wheel * x * (span - x) for x in wheels) / (2.0 * height * span * number)
        thrust += weight * span**2 / (4.0 * height * number)
    right = wheel * sum(wheels) / span + weight * span / 2.0 + side * height / span
    left = v["trolley_load"] + weight * span - right
    # The side force acts to the right at the height of the girder.
    feet = (thrust - side / 2.0, thrust + side / 2.0) if rigid else (-side, 0.0)
    corners = (-feet[0] * height, -feet[1] * height)

    def moment(x: float) -> float:
        value = corners[0] + left * x - weight * x * x / 2.0
        return value - sum(wheel * (x - w) for w in wheels if x > w)

    places = [0.0, span, *wheels]
    if weight > 0.0:
        for passed in (0, 1, 2):
            x = (left - passed * wheel) / weight
            low, high = (0.0, *wheels, span)[passed : passed + 2]
            if low <= x <= high:
                places.append(x)
    girder = max(moment(x) for x in places)
    if left < -1e-9 or right < -1e-9:
        ctx.warn("leg_lifts", "One leg lifts off the rail. Add the weight of the legs or check the stability.")
    return {
        "girder_moment": girder,
        "left_corner_moment": corners[0],
        "right_corner_moment": corners[1],
        "leg_moment": max(abs(value) for value in corners),
        "thrust": thrust,
        "left_foot_force": feet[0],
        "right_foot_force": feet[1],
        "left_reaction": left,
        "right_reaction": right,
        "stiffness_ratio": ratio if rigid else None,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gantry crane frame: girder and leg moments",
        version="1.0.0",
        summary="Moments in the girder and the legs, reactions and outward thrust of a gantry crane frame from the trolley, the girder weight and a side force, with two rigid legs or one rigid and one hinged leg.",
        keywords=(
            "gantry crane frame analysis",
            "gantry crane leg moment",
            "goliath crane portal frame",
            "gantry crane leg thrust",
            "flexible leg gantry",
            "门式起重机 门架 内力",
            "龙门吊 支腿 弯矩",
            "刚性腿 柔性腿",
        ),
        inputs=(
            Param(
                "legs",
                "two_rigid: both legs are stiffly joined to the girder. one_hinged: the left leg is stiff, the right leg is hinged at the top.",
                kind="choice",
                choices=("two_rigid", "one_hinged"),
            ),
            positive("span", "Distance between the centre lines of the legs.", "m", "l"),
            positive("leg_height", "From the rail to the centre line of the girder.", "m", "h"),
            positive("girder_inertia", "Moment of inertia of the girder.", "cm**4", "I_1", required=False),
            positive(
                "leg_inertia",
                "Moment of inertia of one leg, a mean value if it tapers.",
                "cm**4",
                "I_2",
                required=False,
            ),
            positive("trolley_load", "Trolley with load and dynamic factor, on all girders of this frame.", "kN", "P"),
            optional_zero(
                "wheel_spacing", "Distance between the two axles of the trolley.", "m", "s", "one point load"
            ),
            Param(
                "trolley_position",
                "Middle of the trolley, from the left leg.",
                unit="m",
                symbol="x",
                required=False,
                default_reason="middle of the span",
                hard_min=0.0,
            ),
            optional_zero("girder_weight", "Weight of the girder for each metre.", "kN/m", "q", "not counted"),
            optional_zero(
                "side_force",
                "Force along the girder, to the right, at the height of the girder: braking of the trolley or wind.",
                "kN",
                "F",
                "no side force",
            ),
        ),
        outputs=(
            Output("girder_moment", "Largest sagging moment in the girder.", "kN*m", "M_g"),
            Output(
                "left_corner_moment",
                "Moment at the left corner. Negative: tension at the top of the girder.",
                "kN*m",
                "M_B",
            ),
            Output("right_corner_moment", "Moment at the right corner.", "kN*m", "M_C"),
            Output("leg_moment", "Largest moment at the top of a leg.", "kN*m", "M_l"),
            Output("thrust", "Force that pushes the feet apart, from vertical loads.", "kN", "H"),
            Output(
                "left_foot_force", "Horizontal force of the rail on the left foot, positive to the right.", "kN", "H_A"
            ),
            Output(
                "right_foot_force", "Horizontal force of the rail on the right foot, positive to the left.", "kN", "H_D"
            ),
            Output("left_reaction", "Vertical load of the left leg, without its own weight.", "kN", "V_A"),
            Output("right_reaction", "Vertical load of the right leg, without its own weight.", "kN", "V_D"),
            Output("stiffness_ratio", "Stiffness ratio of girder and leg.", "1", "k"),
        ),
        formulas=(
            "k = I_1·h/(I_2·l), N = 2·k + 3, x_1 = x − s/2, x_2 = x + s/2",
            "Two rigid legs: H = 3·(P/2)·Σ x_i·(l − x_i)/(2·h·l·N) + q·l²/(4·h·N); one hinged leg: H = 0",
            "V_D = P·x/l + q·l/2 + F·h/l, V_A = P + q·l − V_D",
            "Two rigid legs: H_A = H − F/2, H_D = H + F/2; one hinged leg: H_A = −F, H_D = 0",
            "M_B = −H_A·h, M_C = −H_D·h, M_l = max(|M_B|, |M_C|)",
            "M_g = max(M_B + V_A·z − q·z²/2 − (P/2)·Σ (z − x_i)) over the length z of the girder",
        ),
        assumptions=(
            "The feet act as hinges and do not move sideways. This gives the largest thrust.",
            "The girder has the same section all along. Shortening from axial force and shear are left out.",
        ),
        limitations=(
            "The flanges of real wheels have play on the rail, so the feet slide out a little and the thrust falls. The girder then carries more. Check the girder also with one hinged leg.",
            "Only the plane of the frame. Loads along the rails and twist of the frame are separate.",
            "Forces only. Take them to the checks of strength and buckling.",
        ),
        sources=(
            Source(
                title="Displacement method for a frame with two legs",
                license_status="own_derivation",
                note="Thrust from equal rotation of girder and leg at each corner, derived for this page and compared with a frame model.",
            ),
            STATICS,
        ),
        related=("mechanical/K-3405", "mechanical/K-2407", "mechanical/G-9101"),
        formula=_formula,
    )
)
