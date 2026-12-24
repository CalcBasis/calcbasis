"""mechanical/K-1110 — lifting a load off the ground with a two-mass model."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-1110"


def _formula(v, ctx):
    load, girder = v["load_mass"], v["girder_mass"]
    beam, rope = v["girder_stiffness"] * 1000.0, v["rope_stiffness"] * 1000.0  # kN/m
    speed, weight = v["hoist_speed"], v["load_mass"] * GRAVITY
    # The rope is pulled in at an even speed while the load still stands on the ground.
    wave = math.sqrt((beam + rope) / girder)
    share = rope / (beam + rope)

    def pull(t):
        return rope * speed * (t - share * (t - math.sin(wave * t) / wave))

    late = (weight / (rope * speed) + share / wave) / (1.0 - share)
    step = max(late / 20000.0, min(late, 2.0 * math.pi / wave / 200.0))
    high = step
    while pull(high) < weight and high < late:
        high += step
    low = high - step
    for _ in range(80):
        mid = 0.5 * (low + high)
        low, high = (mid, high) if pull(mid) < weight else (low, mid)
    start = 0.5 * (low + high)
    sink = share * speed * (start - math.sin(wave * start) / wave)
    sink_speed = share * speed * (1.0 - math.cos(wave * start))
    # Free vibration about the steady lift, in the two modes.
    u = (sink - weight / beam, sink + weight / rope + weight / beam - speed * start)
    # At lift-off the rope pulls with the weight, so u_1 + u_2 = 0.
    u = (u[0], -u[0])
    w = (sink_speed, -speed)
    a11, a12, a22 = (beam + rope) / girder, rope / girder, rope / load
    middle, spread = 0.5 * (a11 + a22), math.sqrt(0.25 * (a11 - a22) ** 2 + a12 * a22)
    squares = (beam * rope / (girder * load) / (middle + spread), middle + spread)
    in_rope = in_beam = 0.0
    for square in squares:
        shape = (a12, square - a11)
        norm = girder * shape[0] ** 2 + load * shape[1] ** 2
        place = (girder * shape[0] * u[0] + load * shape[1] * u[1]) / norm
        pace = (girder * shape[0] * w[0] + load * shape[1] * w[1]) / norm
        size = math.hypot(place, pace / math.sqrt(square))
        in_rope += rope * abs(shape[0] + shape[1]) * size
        in_beam += beam * abs(shape[0]) * size
    if in_rope > weight:
        ctx.warn("rope_slack", "The rope can go slack after lift-off. The load then falls into the rope again.")
    joint = beam * rope / (beam + rope)
    return {
        "lift_time": start,
        "first_frequency": math.sqrt(squares[0]) / (2.0 * math.pi),
        "second_frequency": math.sqrt(squares[1]) / (2.0 * math.pi),
        "rope_force": weight + in_rope,
        "rope_factor": 1.0 + in_rope / weight,
        "girder_force": weight + in_beam,
        "girder_factor": 1.0 + in_beam / weight,
        "simple_factor": 1.0 + speed * math.sqrt(joint / load) / GRAVITY,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hoisting a load off the ground: dynamic factor",
        version="1.0.0",
        summary="Largest rope force and girder force when a crane lifts a load off the ground at full hoisting speed, from a model with two masses and two springs, with the two natural frequencies.",
        keywords=(
            "hoisting dynamic factor two mass model",
            "crane lifting off ground impact",
            "hoist load coefficient rope stiffness",
            "起升动载系数 两质量模型",
            "起重机 起升离地 冲击",
            "钢丝绳 刚度 动载",
        ),
        inputs=(
            positive("load_mass", "Mass of the load.", "t", "m_Q"),
            positive(
                "girder_mass", "Mass that moves with the hoist: trolley plus about half of the girder.", "t", "m_1"
            ),
            positive("girder_stiffness", "Stiffness of girder or boom at the hoist.", "kN/mm", "c_1"),
            positive("rope_stiffness", "Stiffness of all falls of the hoist rope together.", "kN/mm", "c_2"),
            positive("hoist_speed", "Speed of the hook when the load leaves the ground.", "m/s", "v"),
        ),
        outputs=(
            Output("lift_time", "Time from the tight rope to lift-off.", "s", "t_1"),
            Output("first_frequency", "Lower natural frequency with the load.", "Hz", "f_1"),
            Output("second_frequency", "Upper natural frequency.", "Hz", "f_2"),
            Output("rope_force", "Largest force in the rope falls.", "kN", "F_max"),
            Output("rope_factor", "Dynamic factor of the rope force.", "1", "φ_2"),
            Output("girder_force", "Largest force on the girder from the load.", "kN", "S_max"),
            Output("girder_factor", "Dynamic factor of the girder.", "1", "φ_1"),
            Output("simple_factor", "Factor of the simple model with one mass.", "1", "φ_0"),
        ),
        formulas=(
            "m_1·y″ + (c_1 + c_2)·y = c_2·v·t until c_2·(v·t − y) = m_Q·g, which gives t_1",
            "m_1·y″ = F − c_1·y, m_Q·z″ = F − m_Q·g, F = c_2·(v·t − y − z) after that",
            "ω² = (a + b)/2 ± √((a − b)²/4 + b·c_2/m_1), a = (c_1 + c_2)/m_1, b = c_2/m_Q, f = ω/(2·π)",
            "F_max = m_Q·g + c_2·(A_1 + A_2), S_max = m_Q·g + c_1·(B_1 + B_2)",
            "φ_2 = F_max/(m_Q·g), φ_1 = S_max/(m_Q·g)",
            "φ_0 = 1 + (v/g)·√(c/m_Q), 1/c = 1/c_1 + 1/c_2",
        ),
        assumptions=(
            "The rope is just tight at the start, and the hoist keeps its speed.",
            "There is no damping, and the peaks of both modes A_i and B_i are added. The true peak is a little lower.",
            "The deflection from the own weight of the girder is there before and is not part of the forces.",
        ),
        limitations=(
            "Codes give their own hoisting factors for design. Use this page to understand or compare them.",
            "A slack rope at the start or a load that is torn loose gives more.",
            "Drives that creep first or speed up slowly give less.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-1001", "mechanical/K-2505", "mechanical/K-1201", "mechanical/K-3004"),
        formula=_formula,
    )
)
