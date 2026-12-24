"""mechanical/R-7403 — Vibration of an external tendon between its holders (JGJ 92)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)
from ._prestress import jgj92, jgj369

CALC_ID = "mechanical/R-7403"


def clamped(slim, mode):
    """Shape numbers α and β of a pulled rod with clamped ends: mode 1 is even about the middle, mode 2 is odd"""
    low, high = mode * math.pi, (mode + 1) * math.pi
    for _ in range(100):
        a = (low + high) / 2.0
        b = math.hypot(a, slim)
        sin, cos, end = math.sin(a / 2.0), math.cos(a / 2.0), math.tanh(b / 2.0)
        size = a * sin + b * end * cos if mode == 1 else a * end * cos - b * sin
        # both functions change their sign once between the limits
        low, high = (a, high) if size * (1.0 if mode == 1 else -1.0) > 0.0 else (low, a)
    a = (low + high) / 2.0
    return a, math.hypot(a, slim)


def _formula(v, ctx):
    pull, mass, length = 1000.0 * v["tendon_force"], v["tendon_mass"], v["free_length"]
    stiff = 1000.0 * v["bending_stiffness"]
    beat = v["structure_frequency"]
    gap = v["frequency_gap"]
    fixed = v["ends"] == "fixed"

    def frequency(x, mode=1):
        if stiff <= 0.0:
            return mode * math.sqrt(pull / mass) / (2.0 * x)
        if fixed:
            a, b = clamped(x * math.sqrt(pull / stiff), mode)
        else:
            a = mode * math.pi
            b = math.hypot(a, x * math.sqrt(pull / stiff))
        return a * b * math.sqrt(stiff / mass) / (2.0 * math.pi * x**2)

    first = frequency(length)
    limit = {"jgj92": 8.0, "jgj369": 12.0}[v["rule"]]
    away = abs(first / beat - 1.0) * 100.0
    wanted = beat * (1.0 + gap / 100.0)
    low, high = 1e-3, 1e4
    for _ in range(200):
        x = math.sqrt(low * high)
        low, high = (x, high) if frequency(x) > wanted else (low, x)
    reach = math.sqrt(low * high)
    if length > limit:
        ctx.warn("long", f"The free length is above the {limit:g} m of the code. Add a holder.")
    if away < gap:
        ctx.warn(
            "resonance",
            "The tendon swings at nearly the same frequency as the structure. Change the distance of the holders.",
        )
    result = {
        "frequency": first,
        "string_frequency": math.sqrt(pull / mass) / (2.0 * length),
        "second_frequency": frequency(length, 2),
        "frequency_ratio": first / beat,
        "distance": away,
        "resonance_length": reach,
        "largest_length": min(reach, limit),
        "utilization": 100.0 * length / min(reach, limit),
    }
    if stiff > 0.0:
        result["slimness"] = length * math.sqrt(pull / stiff)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of an external tendon between its holders (JGJ 92)",
        version="1.0.0",
        summary="Natural frequency of the free length of an external tendon with its bending stiffness, the largest distance of the holders that keeps it away from the frequency of the structure, and the length limits of JGJ 92 and JGJ 369.",
        keywords=(
            "external tendon",
            "tendon vibration",
            "free length",
            "string frequency",
            "tendon holder",
            "体外束",
            "自由段长度",
            "振动频率",
            "减振",
            "JGJ 92",
        ),
        inputs=(
            positive("tendon_force", "Force in the tendon after losses.", "kN", "T"),
            positive("tendon_mass", "Mass of the tendon per metre, with its duct and filling.", "kg/m", "m"),
            positive("free_length", "Free length between two holders.", "m", "L"),
            positive(
                "structure_frequency", "Frequency of the structure or of the machine that shakes it.", "Hz", "f_s"
            ),
            zero(
                "bending_stiffness",
                "Bending stiffness of the tendon.",
                "kN*m**2",
                "EI",
                "a string without bending stiffness",
            ),
            Param(
                "ends",
                "hinged: the holders let the tendon turn. fixed: they clamp it.",
                kind="choice",
                choices=("hinged", "fixed"),
                default="hinged",
                default_reason="the lower frequency",
            ),
            Param(
                "rule",
                "jgj92: at most 8 m. jgj369: at most 12 m without a damper.",
                kind="choice",
                choices=("jgj92", "jgj369"),
                default="jgj92",
                default_reason="the stricter limit",
            ),
            Param(
                "frequency_gap",
                "Smallest distance of the two frequencies that you ask for.",
                unit="percent",
                symbol="p",
                default=20.0,
                default_reason="common choice, not from a code",
                hard_min=1.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("frequency", "First frequency of the tendon.", "Hz", "f_1"),
            Output("string_frequency", "The same without bending stiffness.", "Hz", "f_0"),
            Output("second_frequency", "Second frequency.", "Hz", "f_2"),
            Output("frequency_ratio", "First frequency over that of the structure.", "1", "r_f"),
            Output("distance", "Distance of the two frequencies.", "percent", "p_f"),
            Output(
                "resonance_length",
                "Largest free length that keeps the tendon above the structure by the asked distance.",
                "m",
                "L_f",
            ),
            Output("largest_length", "Smaller value of this length and of the limit of the code.", "m", "L_max"),
            Output("utilization", "Free length over that.", "percent", "η"),
            Output("slimness", "Free length over the length in which the ends bend the tendon.", "1", "ξ"),
        ),
        formulas=(
            "f_0 = √(T/m)/(2·L), ξ = L·√(T/EI)",
            "hinged: f_1 = f_0·√(1 + (π/ξ)²), f_2 = 2·f_0·√(1 + (2·π/ξ)²)",
            "fixed: f_1 and f_2 = α·β·√(EI/m)/(2·π·L²), β² = α² + ξ²",
            "fixed: tan(α_1/2) = −β_1/α_1·tanh(β_1/2), tan(α_2/2) = α_2/β_2·tanh(β_2/2)",
            "p_f = |f_1/f_s − 1|",
            "L_f: f_1(L_f) = f_s·(1 + p)",
            "L_max = min(L_f, 8 m or 12 m)",
        ),
        assumptions=("The tendon is straight, and its sag is small. The holders do not move.",),
        limitations=(
            "JGJ 92-2016, 5.4.2 allows 8 m. JGJ 369-2016 allows 12 m and advises dampers above that.",
            "The distance of the frequencies is your choice. The two codes give only the length.",
            "The tendon can also swing at its higher frequencies. Compare them with the structure when it shakes strongly.",
        ),
        sources=(
            jgj92("5.4.2", "Largest free length of an external tendon."),
            jgj369("9.1.3", "Largest free length without a damper."),
            statics,
        ),
        related=(
            "mechanical/R-7401",
            "mechanical/R-7405",
        ),
        formula=_formula,
    )
)
