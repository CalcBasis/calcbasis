"""mechanical/M-8013 — vibration of a cam follower."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._cam import ANGLE, LAW, LIFT, MOTION, SPEED, stroke_of
from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-8013"
OSCILLATOR = Source(
    title="Mass on a spring whose foot follows the cam",
    license_status="own_derivation",
    note="With the error z between the real and the ideal motion: z'' + 2·ζ·ω·z' + ω²·z = −s''. The solution is the convolution of s'' with the decaying "
    "sine of the free vibration, worked out piece by piece with Gauss points. After the stroke the vibration goes on freely.",
)
NODES = (
    (0.5 - math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 6.0, (322.0 - 13.0 * math.sqrt(70.0)) / 1800.0),
    (0.5 - math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 6.0, (322.0 + 13.0 * math.sqrt(70.0)) / 1800.0),
    (0.5, 64.0 / 225.0),
    (0.5 + math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 6.0, (322.0 + 13.0 * math.sqrt(70.0)) / 1800.0),
    (0.5 + math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 6.0, (322.0 - 13.0 * math.sqrt(70.0)) / 1800.0),
)


def _formula(v, ctx):
    zeta = v["damping_ratio"]
    given = exactly_one(CALC_ID, v, "stiffness", "natural_frequency")
    if given == "stiffness" and v["moving_mass"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: moving_mass is needed with the stiffness.",
            hint="Give the mass of the follower, or natural_frequency instead of the stiffness.",
        )
    own = (
        math.sqrt(v["stiffness"] * 1e3 / v["moving_mass"])
        if given == "stiffness"
        else 2.0 * math.pi * v["natural_frequency"]
    )
    stroke = stroke_of({**v, "direction": "rise"})
    speed = v["speed"] * math.pi / 30.0
    time = stroke.angle / speed
    cycles = own * time / (2.0 * math.pi)
    if cycles > 200.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stroke lasts {cycles:.4g} periods of the follower.",
            hint="The follower is so stiff that it follows the cam; vibration does not matter.",
        )
    # everything in x = t/time; the root per unit of x
    turn = 2.0 * math.pi * cycles
    damped = turn * math.sqrt(1.0 - zeta**2)
    root = complex(-zeta * turn, damped)

    def move(state: complex, x: float, dx: float, piece) -> complex:
        return cmath.exp(root * dx) * state + dx * sum(
            weight * cmath.exp(root * dx * (1.0 - at)) * piece(x + at * dx)[2] for at, weight in NODES
        )

    def error(state: complex) -> float:
        return -state.imag / damped

    def drift(state: complex) -> float:
        return -(root * state).imag / damped

    state, old_speed, worst = 0j, 0.0, 0.0
    for start, end, piece in stroke.pieces:
        state += piece(start)[1] - old_speed  # a step of the ideal speed is a blow
        old_speed = piece(end)[1]
        count = max(12, math.ceil((end - start) * max(80.0, 24.0 * cycles)))
        dx = (end - start) / count
        for j in range(count):
            x = start + j * dx
            after = move(state, x, dx, piece)
            worst = max(worst, abs(error(after)))
            if drift(state) * drift(after) < 0.0:
                low, high, sign = 0.0, dx, drift(state) > 0.0
                for _ in range(40):
                    middle = (low + high) / 2.0
                    low, high = (
                        (middle, high) if (drift(move(state, x, middle, piece)) > 0.0) == sign else (low, middle)
                    )
                worst = max(worst, abs(error(move(state, x, (low + high) / 2.0, piece))))
            state = after
    state -= old_speed
    left = abs(state) / damped  # envelope of the free vibration
    rigid = stroke.highest(lambda s, _: abs(s[2]))[0] * speed**2 / 1e3  # m/s²
    lift = v["lift"]
    out = {
        "residual_amplitude": left * lift * 1e3,
        "largest_error": max(worst, 0.0) * lift * 1e3,
        "residual_share": 100.0 * left,
        "residual_acceleration": left * lift * own**2 / 1e3,
        "period_ratio": cycles,
        "natural_frequency_result": own / (2.0 * math.pi),
        "stroke_time": time,
    }
    if rigid > 0.0:
        out["rigid_acceleration"] = rigid
        out["dynamic_factor"] = worst * lift * own**2 / 1e3 / rigid
    if v["moving_mass"] is not None:
        out["largest_spring_force"] = v["moving_mass"] * own**2 * worst * lift / 1e3
    if v["allowed_amplitude"] is not None:
        size = out["residual_amplitude"]
        if size > v["allowed_amplitude"]:
            ctx.warn("still_moving", "The follower swings more than allowed when the dwell begins.")
            if zeta > 0.0:
                out["settling_time"] = math.log(size / v["allowed_amplitude"]) / (zeta * own)
        else:
            out["settling_time"] = 0.0
    if cycles < 3.0:
        ctx.warn(
            "soft_follower", "The stroke lasts less than three periods of the follower. It hardly follows the cam."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cam follower vibration after the stroke",
        version="1.0.0",
        summary="How far an elastic cam follower strays from its motion law during the stroke and how much it still swings in the dwell, for eight motion laws.",
        keywords=(
            "cam follower vibration",
            "residual vibration",
            "cam dynamics",
            "follower natural frequency",
            "dwell vibration",
            "elastic follower",
            "凸轮振动",
            "从动件振动",
            "残余振动",
            "凸轮动力学",
            "弹性从动件",
        ),
        inputs=(
            LAW,
            LIFT,
            ANGLE,
            SPEED,
            positive("moving_mass", "Mass that moves with the follower.", "kg", "m", required=False),
            optional("stiffness", "Stiffness of the parts between cam and mass.", "N/mm", "k"),
            optional("natural_frequency", "Natural frequency of the follower on the resting cam.", "Hz", "f_n"),
            Param(
                "damping_ratio",
                "Damping ratio of the follower.",
                unit="1",
                symbol="ζ",
                default=0.0,
                default_reason="no damping, on the safe side",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("allowed_amplitude", "Vibration that is allowed in the dwell.", "um", "x_zul"),
        ),
        outputs=(
            Output("residual_amplitude", "Amplitude at the start of the dwell.", "um", "x_r"),
            Output("largest_error", "Largest distance from the ideal motion in the stroke.", "um", "z_max"),
            Output("dynamic_factor", "Largest elastic acceleration over that of a rigid follower.", "1", "K_d"),
            Output("residual_share", "Amplitude in the dwell over the lift.", "percent", "q"),
            Output("residual_acceleration", "Acceleration of the vibration in the dwell.", "m/s**2", "a_r"),
            Output("rigid_acceleration", "Largest acceleration of the motion law.", "m/s**2", "a_max"),
            Output("largest_spring_force", "Largest dynamic force in the elastic parts.", "N", "F_d"),
            Output("period_ratio", "Periods of the follower in one stroke.", "1", "λ"),
            Output("natural_frequency_result", "Natural frequency of the follower.", "Hz", "f"),
            Output("stroke_time", "Time of the stroke.", "s", "t_h"),
            Output("settling_time", "Time until the vibration has fallen to the allowed value.", "s", "t_s"),
        ),
        formulas=(
            "ω = √(k/m) = 2·π·f, t_h = β/(2·π·n), λ = f·t_h",
            "z'' + 2·ζ·ω·z' + ω²·z = −s''(t), z = z' = 0 at the start",
            "z_max = max|z| for 0 ≤ t ≤ t_h",
            "x_r = √{z² + [(z' + ζ·ω·z)/ω_d]²} at t = t_h, ω_d = ω·√(1 − ζ²)",
            "K_d = ω²·z_max/a_max, a_r = ω²·x_r, F_d = m·ω²·z_max, q = x_r/h",
            "t_s = ln(x_r/x_zul)/(ζ·ω)",
        ),
        assumptions=(
            "One mass on one spring; the follower stays on the cam and was at rest before the stroke.",
            "The cam turns evenly.",
        ),
        limitations=(
            "The closing spring, play and the stiffness of the camshaft are not included.",
            "Errors of the cam surface excite vibration as well.",
        ),
        sources=(OSCILLATOR, MOTION),
        related=("mechanical/M-8001", "mechanical/M-8008", "mechanical/M-8009"),
        formula=_formula,
    )
)
