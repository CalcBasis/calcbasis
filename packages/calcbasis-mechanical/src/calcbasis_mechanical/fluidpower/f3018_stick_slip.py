"""mechanical/F-3018 — stick-slip of a slow cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3018"

STICK_SLIP = Source(
    title="CalcBasis derivation: mass pulled through a spring with a higher friction at rest than in motion",
    license_status="own_derivation",
    note="The motion after breaking loose is a damped oscillation around the steady speed. The load sticks again when its "
    "speed comes back to zero; the speed at which this just does not happen any more is the lowest steady speed.",
)


def _least_speed(damping: float) -> float:
    """Lowest steady speed over ΔF/√(c·m), from the damped motion after breaking loose."""
    if damping >= 1.0:
        return 0.0
    wave = math.sqrt(1.0 - damping**2)

    def rebound(speed: float) -> float:
        # speed difference z' = e^(−Dτ)·[s·cos(wτ) + (D·s − 1)/w·sin(wτ)]; its highest value after the first swing
        side = (damping * speed - 1.0) / wave
        # z'' = 0: tan(wτ) = (w·side − D·s)/(w·s + D·side); the first zero is the swing forward, the second the way back
        angle = math.atan2(wave * side - damping * speed, wave * speed + damping * side)
        first = angle % math.pi
        second = first + math.pi
        return math.exp(-damping * second / wave) * (speed * math.cos(second) + side * math.sin(second))

    low, high = 0.0, 1.0
    while rebound(high) > high:
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if rebound(middle) > middle:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _formula(v, ctx):
    excess = v["static_friction"] - v["sliding_friction"]  # N
    stiff = v["stiffness"] * 1000.0  # N/m
    damping = v["damping_ratio"]
    natural = math.sqrt(stiff / v["mass"])  # rad/s
    least = _least_speed(damping) * excess / (v["mass"] * natural)  # m/s
    swing = 1.0 + (math.exp(-math.pi * damping / math.sqrt(1.0 - damping**2)) if damping < 1.0 else 0.0)
    jump = excess / stiff * swing  # m
    out = {
        "least_steady_speed": 1000.0 * least,
        "jump_length": 1000.0 * jump,
        "natural_frequency": natural / (2.0 * math.pi),
        "breakaway_stretch": 1000.0 * v["static_friction"] / stiff,
    }
    if v["speed"] is not None:
        wanted = v["speed"] / 1000.0
        if least > 0.0:
            out["speed_ratio"] = wanted / least
        if wanted < least * (1.0 - 1e-9):
            out["rest_time"] = jump / wanted
            ctx.warn("stick_slip", "At this speed the cylinder moves in jumps instead of evenly.")
        out["needed_stiffness"] = stiff / 1000.0 * (least / wanted) ** 2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stick-slip of a slow cylinder: lowest steady speed",
        version="1.0.0",
        summary=(
            "Lowest speed at which a cylinder or slide still moves evenly, from the moved mass, the stiffness of "
            "the oil column, the damping and the friction at rest and in motion, with the length of the jumps "
            "below that speed."
        ),
        keywords=(
            "stick-slip",
            "lowest steady cylinder speed",
            "jerky slow movement of a cylinder",
            "creep speed of a slide",
            "cylinder judders at low speed",
            "爬行",
            "液压缸爬行",
            "最低稳定速度",
            "低速爬行临界速度",
            "油缸低速抖动",
        ),
        inputs=(
            positive("mass", "Mass moved by the cylinder.", "kg", "m"),
            positive(
                "stiffness", "Stiffness of the oil column that moves the mass, see mechanical/F-8301.", "N/mm", "c"
            ),
            positive("static_friction", "Friction force at rest, of seals and guides together.", "N", "F_H"),
            Param(
                "sliding_friction", "Friction force just after breaking loose.", unit="N", symbol="F_G", hard_min=0.0
            ),
            Param(
                "damping_ratio",
                "Damping ratio of the drive, from a measurement or by experience.",
                symbol="D",
                hard_min=0.01,
                hard_max=5.0,
            ),
            positive("speed", "Wanted speed, to check it.", "mm/s", "v", required=False),
        ),
        checks=(
            Check(
                "friction_falls",
                "hard",
                "The friction at rest must be larger than the friction in motion.",
                lambda v: v["static_friction"] > v["sliding_friction"],
                hint="With equal friction there is no stick-slip.",
            ),
        ),
        outputs=(
            Output("least_steady_speed", "Lowest speed at which the load does not stick again.", "mm/s", "v_k"),
            Output("jump_length", "Length of one jump at a very low speed.", "mm", "s_j"),
            Output("natural_frequency", "Natural frequency of mass and oil column.", "Hz", "f_0"),
            Output("breakaway_stretch", "Compression of the oil column before the load breaks loose.", "mm", "s_H"),
            Output("speed_ratio", "Wanted speed over the lowest steady one.", "1", "k_v"),
            Output("rest_time", "Rest between two jumps at the wanted speed, about.", "s", "t_H"),
            Output(
                "needed_stiffness",
                "Stiffness at which the wanted speed is just steady, with the same damping ratio.",
                "N/mm",
                "c_w",
            ),
        ),
        formulas=(
            "ω = √(c/m), f_0 = ω/(2π), ΔF = F_H − F_G",
            "v_k = s_k(D)·ΔF/√(c·m)",
            "z″ + 2D·z′ + z = 0, z′(0) = s, z″(0) = −1",
            "s_k: s = max z′ after the first swing",
            "s_k ≈ 1/√(4π·D) for a small damping",
            "s_j = ΔF/c·[1 + e^(−π·D/√(1 − D²))], s_H = F_H/c",
            "t_H = s_j/v, c_w = c·(v_k/v)²",
        ),
        assumptions=(
            (
                "The oil behind the piston flows in evenly, so the compressed oil column acts as a spring between "
                "pump and load."
            ),
            ("The friction falls at once from its value at rest to a constant value in motion."),
        ),
        limitations=(
            (
                "With a friction that changes gradually with the speed, as in a lubricated guide, the true limit "
                "can be lower or higher: use the result to compare designs."
            ),
            ("The damping has a strong influence and is seldom known well."),
        ),
        sources=(STICK_SLIP,),
        related=(
            "mechanical/F-8301",
            "mechanical/F-3002",
            "mechanical/F-1410",
            "mechanical/F-8107",
        ),
        formula=_formula,
    )
)
