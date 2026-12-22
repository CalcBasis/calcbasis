"""mechanical/M-5604 — transmissibility and choice of vibration mounts."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._isolation import DAMPING, GRAVITY, ISOLATION

CALC_ID = "mechanical/M-5604"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "mount_stiffness", "static_deflection", "isolation")
    mass, count, zeta = v["mass"], v["mounts"], v["damping_ratio"]
    drive = 2.0 * math.pi * v["excitation_frequency"]
    if given == "isolation":
        goal = 1.0 - v["isolation"] / 100.0
        if goal <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: 100 % isolation cannot be reached.",
                hint="Give a value below 100 %; 80 to 95 % is usual.",
            )
        half = zeta**2 * 2.0 * (1.0 - goal**2) / goal**2 + 1.0  # x² − 2·half·x + 1 − 1/goal² = 0 for x = r²
        square = half + math.sqrt(half**2 + 1.0 / goal**2 - 1.0)
        total = mass * drive**2 / square
    elif given == "static_deflection":
        total = mass * GRAVITY / (v["static_deflection"] / 1000.0)
    else:
        total = count * v["mount_stiffness"] * 1000.0
    natural = math.sqrt(total / mass)
    ratio = drive / natural
    damp = (2.0 * zeta * ratio) ** 2
    below = (1.0 - ratio**2) ** 2 + damp
    passed = math.sqrt((1.0 + damp) / below)
    out = {
        "natural_frequency": natural / (2.0 * math.pi),
        "frequency_ratio": ratio,
        "transmissibility": passed,
        "isolation_reached": 100.0 * (1.0 - passed),
        "level_reduction": -20.0 * math.log10(passed),
        "stiffness_per_mount": total / count / 1000.0,
        "deflection": mass * GRAVITY / total * 1000.0,
        "load_per_mount": mass * GRAVITY / count,
        "resonance_transmissibility": _peak(zeta),
    }
    if v["exciting_force"] is not None:
        out["transmitted_force"] = v["exciting_force"] * passed
        out["machine_amplitude"] = v["exciting_force"] / total / math.sqrt(below) * 1000.0
    if ratio <= math.sqrt(2.0) * (1.0 + 1e-9):
        ctx.warn(
            "no_isolation",
            "The exciting frequency is below √2 times the natural frequency. The mounts pass on more than a rigid floor would. "
            "Use softer mounts.",
        )
    elif ratio < 2.0 * (1.0 - 1e-9):
        ctx.warn(
            "weak_isolation",
            "The frequency ratio is below 2. A small error in stiffness brings the machine near resonance.",
        )
    return out


def _peak(zeta: float) -> float:
    """Largest transmissibility over all frequencies."""
    square = (math.sqrt(1.0 + 8.0 * zeta**2) - 1.0) / (4.0 * zeta**2)
    damp = 4.0 * zeta**2 * square
    return math.sqrt((1.0 + damp) / ((1.0 - square) ** 2 + damp))


register(
    Calculation(
        id=CALC_ID,
        name="Vibration isolation: transmissibility and choice of mounts",
        version="1.0.0",
        summary="Share of a vibration that passes through springs or rubber mounts, or the stiffness and static deflection of the "
        "mounts for a wanted isolation.",
        keywords=(
            "vibration isolation",
            "transmissibility",
            "vibration mount",
            "rubber mount selection",
            "isolation efficiency",
            "static deflection",
            "隔振",
            "隔振传递率",
            "隔振器选型",
            "减振垫",
            "隔振效率",
        ),
        inputs=(
            positive("mass", "Mass of the machine with its base.", "kg", "m"),
            Param("mounts", "Number of equal mounts.", symbol="z", whole=True, hard_min=1),
            positive(
                "excitation_frequency",
                "Lowest frequency to isolate, in most cases the speed of the machine.",
                "Hz",
                "f",
            ),
            positive(
                "isolation",
                "Wanted isolation: share of the vibration that does not pass. Give this, the stiffness or the deflection.",
                "percent",
                "η_w",
                required=False,
                hard_max=100.0,
            ),
            positive("mount_stiffness", "Dynamic stiffness of one mount.", "N/mm", "k", required=False),
            positive("static_deflection", "Deflection of the mounts under the weight.", "mm", "δ", required=False),
            DAMPING,
            positive("exciting_force", "Amplitude of the force that shakes the machine.", "N", "F_0", required=False),
        ),
        outputs=(
            Output("transmissibility", "Force passed to the floor over exciting force.", "1", "T"),
            Output("isolation_reached", "Share of the vibration that does not pass.", "percent", "η"),
            Output("level_reduction", "The same as a level in decibels.", "1", "ΔL"),
            Output("natural_frequency", "Vertical natural frequency on the mounts.", "Hz", "f_0"),
            Output("frequency_ratio", "Exciting over natural frequency.", "1", "r"),
            Output("stiffness_per_mount", "Stiffness of each mount.", "N/mm", "k_m"),
            Output("deflection", "Static deflection with this stiffness.", "mm", "δ_m"),
            Output("load_per_mount", "Weight on each mount.", "N", "F_m"),
            Output("resonance_transmissibility", "Largest transmissibility while the machine runs up.", "1", "T_max"),
            Output("transmitted_force", "Amplitude of the force on the floor.", "N", "F_T"),
            Output("machine_amplitude", "Amplitude of the machine.", "mm", "x_0"),
        ),
        formulas=(
            "f_0 = √(z·k/m)/(2π) = √(g/δ)/(2π), r = f/f_0",
            "T = √((1 + (2·ζ·r)²)/((1 − r²)² + (2·ζ·r)²)), η = 1 − T, ΔL = −20·log10(T)",
            "wanted isolation: r² = A + √(A² + 1/T² − 1), A = 1 + 2·ζ²·(1/T² − 1)",
            "k_m = m·(2π·f_0)²/z, δ_m = g/(2π·f_0)², F_m = m·g/z",
            "T_max = T at r² = (√(1 + 8·ζ²) − 1)/(4·ζ²)",
            "F_T = T·F_0, x_0 = F_0/(z·k_m·√((1 − r²)² + (2·ζ·r)²))",
        ),
        assumptions=(
            "The machine moves only up and down and each mount carries the same load.",
            "The floor is much stiffer than the mounts. The mounts are linear with viscous damping.",
        ),
        limitations=(
            "Rubber is stiffer for vibration than for a steady load, often by 1.2 to 2 times. Use the dynamic stiffness; the real "
            "static deflection is then larger than δ_m.",
            "Machines whose weight is not centred need mechanical/M-5605.",
        ),
        sources=(ISOLATION,),
        related=("mechanical/M-5605", "mechanical/M-5606", "mechanical/M-5107"),
        formula=_formula,
    )
)
