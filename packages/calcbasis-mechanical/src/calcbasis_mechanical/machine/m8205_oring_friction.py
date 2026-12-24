"""mechanical/M-8205 — friction of an O-ring that moves in a cylinder or on a rod."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._oring import eriks
from ._strength import optional

CALC_ID = "mechanical/M-8205"
CONTACT = Source(
    title="Behavioral Study of Elastomeric O-Rings Built into Coaxial Sealing Systems",
    publisher="A. Deaconescu, T. Deaconescu, Polymers 17 (2025) 1275",
    license_status="method_cited",
    year=2025,
    section="Equations (1), (2), (8), (12) and (15) to (17)",
    url="https://www.mdpi.com/2073-4360/17/9/1275",
    note="Read on 2026-12-23 for the contact width (Lindley), the contact pressure, the modulus from the Shore hardness and the wider "
    "contact under pressure. Equation (16) is printed with +0.6403 in the exponent; −0.6403 as in equations (12) and (17) is used.",
)
SUM = Source(
    title="Friction as coefficient times contact force",
    license_status="own_derivation",
    note="The contact pressure from the squeeze is a half ellipse, so its force per length is π/4·b_0·p_max. The fluid adds the "
    "pressure s·p over the whole contact width. The sum times the length of the contact line and the friction coefficient is the "
    "friction. The sum of the two parts is our own step.",
)
BREAKAWAY = eriks(
    "Friction, page 134",
    "Read for the start after a long rest: 2 to 5 times the running friction after 10 days, and for the usual squeeze.",
)
POISSON = 0.496
SHAPE = 0.083


def _formula(v, ctx):
    cord, depth = v["cord_diameter"], v["gland_depth"]
    squeeze = (cord - depth) / cord
    if squeeze <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gland is as deep as the cord or deeper, so the ring is not squeezed.",
            hint="gland_depth is the distance from the groove bottom to the sliding surface.",
        )
    if squeeze > 0.30 * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the squeeze is {100.0 * squeeze:.3g} %. The contact formula is used up to 30 %.",
            hint="Moving O-rings usually have 10 to 20 % squeeze.",
        )
    count = whole(CALC_ID, v["ring_count"], "ring_count", 1)
    pressure = 0.1 * v["pressure"]  # MPa
    modulus = 10.0 ** (0.0235 * v["hardness"] - 0.6403)
    stiff = 1.0 - POISSON**2
    shape = 1.25 * squeeze**1.5 + 50.0 * squeeze**6
    width = cord * math.sqrt(6.0 / math.pi * shape)
    peak = width / cord * modulus / (2.0 * stiff)
    passed = POISSON / (1.0 - POISSON)
    wide = min(width + cord * 2.0 * stiff * passed * pressure * SHAPE / modulus, cord)
    from_squeeze = math.pi / 4.0 * width * peak
    from_fluid = passed * pressure * wide
    line = math.pi * v["sliding_diameter"] * count
    friction = v["friction_coefficient"] * line
    running = friction * (from_squeeze + from_fluid)
    out = {
        "friction_force": running,
        "squeeze_friction": friction * from_squeeze,
        "pressure_friction": friction * from_fluid,
        "breakaway_low": 2.0 * running,
        "breakaway_high": 5.0 * running,
        "squeeze": 100.0 * squeeze,
        "modulus": modulus,
        "contact_width": wide,
        "contact_width_free": width,
        "peak_pressure": peak,
        "squeeze_line_force": from_squeeze,
        "fluid_line_force": from_fluid,
    }
    if v["sliding_speed"] is not None:
        out["heat"] = running * v["sliding_speed"]
        if v["sliding_speed"] > 0.5 * (1.0 + 1e-12):
            ctx.warn("fast", "Above 0.5 m/s an O-ring is not a good moving seal.")
    if squeeze > 0.20 * (1.0 + 1e-12):
        ctx.warn("high_squeeze", "A moving O-ring with more than 20 % squeeze has much friction and wears fast.")
    if pressure > 5.0 * (1.0 + 1e-12):
        ctx.warn("back_up_ring", "Above 50 bar a moving O-ring needs a back-up ring. Its friction is not included.")
    if wide >= cord * (1.0 - 1e-12):
        ctx.warn("full_contact", "The contact is as wide as the cord. The pressure is beyond the contact model.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="O-ring sliding friction",
        version="1.0.0",
        summary="Friction force of an O-ring on a piston or a rod from squeeze, hardness, pressure and friction coefficient, with the force "
        "to start after a long rest and the heat.",
        keywords=(
            "O-ring friction",
            "O-ring friction force",
            "dynamic O-ring seal",
            "O-ring breakaway force",
            "O-ring contact pressure",
            "O-ring squeeze force",
            "piston O-ring drag",
            "O形圈摩擦力",
            "O型圈动密封",
            "O形圈动摩擦",
            "密封圈摩擦力",
            "O形圈接触压力",
        ),
        inputs=(
            positive("cord_diameter", "Cord diameter of the O-ring.", "mm", "d_2"),
            positive("gland_depth", "Distance from the groove bottom to the sliding surface.", "mm", "t"),
            positive("sliding_diameter", "Diameter of the sliding surface: bore or rod.", "mm", "D"),
            positive(
                "friction_coefficient",
                "Friction coefficient of rubber on metal. It changes a lot with oil, speed and surface, so take a measured value.",
                None,
                "μ",
                hard_max=5.0,
            ),
            Param(
                "hardness",
                "Hardness of the rubber in Shore A.",
                unit="1",
                symbol="H",
                default=70.0,
                default_reason="the usual hardness",
                hard_min=20.0,
                hard_max=80.0,
            ),
            Param(
                "pressure",
                "Pressure of the fluid.",
                unit="bar",
                symbol="p",
                default=0.0,
                default_reason="no pressure",
                hard_min=0.0,
                hard_max=400.0,
            ),
            positive(
                "ring_count",
                "Number of equal rings.",
                None,
                "n",
                required=False,
                default=1.0,
                default_reason="one ring",
            ),
            optional("sliding_speed", "Sliding speed, for the heat.", "m/s", "v"),
        ),
        outputs=(
            Output("friction_force", "Friction force while the ring slides.", "N", "F_f"),
            Output("squeeze_friction", "Part of it from the squeeze.", "N", "F_q"),
            Output("pressure_friction", "Part of it from the pressure of the fluid.", "N", "F_p"),
            Output("breakaway_low", "Force to start after 10 days at rest, lower value.", "N", "F_1"),
            Output("breakaway_high", "Force to start after 10 days at rest, upper value.", "N", "F_2"),
            Output("squeeze", "Squeeze of the cord.", "percent", "ε"),
            Output("contact_width", "Width of the contact under pressure.", "mm", "b_1"),
            Output("peak_pressure", "Highest contact pressure from the squeeze alone.", "MPa", "p_m"),
            Output("heat", "Heat from the friction.", "W", "Q"),
            Output("contact_width_free", "Width of the contact without fluid pressure.", "mm", "b_0", True),
            Output("modulus", "Modulus of elasticity of the rubber.", "MPa", "E", True),
            Output("squeeze_line_force", "Contact force per length from the squeeze.", "N/mm", "q_0", True),
            Output("fluid_line_force", "Contact force per length from the fluid.", "N/mm", "q_p", True),
        ),
        formulas=(
            "ε = (d_2 − t)/d_2, E = 10^(0.0235·H − 0.6403) MPa",
            "b_0 = d_2·√(6/π·(1.25·ε^1.5 + 50·ε⁶)), p_m = b_0/d_2·E/(2·(1 − ν²)), ν = 0.496",
            "b_1 = b_0 + d_2·2·(1 − ν²)·s·p·0.083/E, s = ν/(1 − ν), b_1 ≤ d_2",
            "q_0 = π/4·b_0·p_m, q_p = s·p·b_1",
            "F_f = μ·π·D·n·(q_0 + q_p), F_1 = 2·F_f, F_2 = 5·F_f, Q = F_f·v",
        ),
        assumptions=(
            "Metal and groove are rigid. Rubber follows a linear law with a modulus from its hardness.",
            "The friction coefficient is the same for both parts of the contact force.",
        ),
        limitations=(
            "The friction coefficient decides the result. A paper on O-rings gives 0.3 to 0.5 for smooth and oiled surfaces, and an oil film "
            "at higher speed can bring it far lower. Measure it if the force matters.",
            "Swelling, heat and stretch of the ring change the squeeze. Use the real cord diameter.",
            "The method was not compared with measured forces.",
        ),
        sources=(CONTACT, SUM, BREAKAWAY),
        related=("mechanical/M-8203", "mechanical/M-8204", "mechanical/F-3014"),
        formula=_formula,
    )
)
