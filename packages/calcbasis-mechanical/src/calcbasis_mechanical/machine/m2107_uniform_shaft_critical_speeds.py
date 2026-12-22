"""mechanical/M-2107 — critical speeds of a uniform shaft under its own mass."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER, section
from ._vibration import ELASTIC_MODULUS, OPERATING_SPEED, compare_speed, rpm

CALC_ID = "mechanical/M-2107"

BEAM = Source(
    title="Bending vibration of a uniform Euler-Bernoulli beam",
    license_status="own_derivation",
    note="ω_i = λ_i²·√(E·I/(μ·L⁴)). The end conditions give the characteristic equations: sin λ = 0 (both ends "
    "hinged), cos λ·cosh λ = 1 (both clamped), tan λ = tanh λ (clamped and hinged), cos λ·cosh λ = −1 (cantilever). "
    "The roots are found numerically.",
)

# Characteristic function divided by cosh λ, and the bracket of the i-th root in units of π.
_EQUATION = {
    "hinged_hinged": lambda x: math.sin(x),
    "clamped_clamped": lambda x: math.cos(x) - 1.0 / math.cosh(x),
    "clamped_hinged": lambda x: math.sin(x) - math.cos(x) * math.tanh(x),
    "cantilever": lambda x: math.cos(x) + 1.0 / math.cosh(x),
}
_CENTER = {"hinged_hinged": 0.0, "clamped_clamped": 0.5, "clamped_hinged": 0.25, "cantilever": -0.5}


def eigenvalue(supports: str, mode: int) -> float:
    """Root λ_i of the characteristic equation."""
    function = _EQUATION[supports]
    middle = (mode + _CENTER[supports]) * math.pi
    low, high = middle - 0.4, middle + 0.4
    rising = function(high) > 0.0
    for _ in range(80):
        middle = 0.5 * (low + high)
        if (function(middle) > 0.0) == rising:
            high = middle
        else:
            low = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    d, bore = v["outer_diameter"], v["inner_diameter"]
    inertia = 0.5 * section(d, bore / d)[0]  # mm⁴
    area = 0.25 * math.pi * (d * d - bore * bore)  # mm²
    mass = v["density"] * area * 1e-6 + v["added_mass"]  # kg/m
    length = v["length"] / 1e3  # m
    base = math.sqrt(v["elastic_modulus"] * inertia * 1e-6 / mass) / length**2  # E·I in N·m²
    values = [eigenvalue(v["supports"], mode) for mode in (1, 2, 3)]
    speeds = [rpm(x * x * base) for x in values]
    out = {
        "critical_speed": speeds[0],
        "second_critical_speed": speeds[1],
        "third_critical_speed": speeds[2],
        "natural_frequency": speeds[0] / 60.0,
        "mass_per_length": mass,
        "eigenvalue": values[0],
    }
    if v["length"] < 10.0 * d:
        ctx.warn(
            "short_shaft",
            "The length is less than ten diameters. Shear deformation and rotary inertia lower the real critical "
            "speeds, the higher ones most.",
        )
    speed = v["operating_speed"]
    if speed is not None:
        out["longest_length"] = v["length"] * math.sqrt(speeds[0] / speed)
        nearest = min(speeds, key=lambda value: abs(speed / value - 1.0))
        compare_speed(ctx, out, speed, speeds[0])
        if nearest != speeds[0] and abs(speed / nearest - 1.0) <= 0.2:
            ctx.warn("near_higher_critical_speed", f"The operating speed is close to the one at {nearest:.4g} rpm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical speeds of a uniform shaft under its own mass",
        version="1.0.0",
        summary=(
            "First three bending critical speeds of a solid or hollow shaft of constant section with evenly "
            "distributed mass, for hinged, clamped and cantilever supports, and the longest length whose first "
            "critical speed still reaches the operating speed."
        ),
        keywords=(
            "critical speed",
            "whirling speed",
            "drive shaft critical speed",
            "propeller shaft",
            "hollow shaft",
            "ball screw critical speed",
            "tube shaft",
            "临界转速",
            "传动轴临界转速",
            "均布质量轴",
            "丝杠临界转速",
            "空心轴",
        ),
        inputs=(
            Param(
                "supports",
                "hinged_hinged: bearings or joints that let the shaft tilt at both ends. clamped_hinged and "
                "clamped_clamped: one or both ends held straight. cantilever: one end clamped, the other free.",
                kind="choice",
                choices=("hinged_hinged", "clamped_hinged", "clamped_clamped", "cantilever"),
            ),
            Param(
                "length",
                "Length between the supports, or the free length of a cantilever.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            ELASTIC_MODULUS,
            Param(
                "density",
                "Density of the shaft material.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "added_mass",
                "Further mass per length that adds no stiffness, such as a sleeve or a filling.",
                unit="kg/m",
                symbol="μ_a",
                default=0.0,
                default_reason="bare shaft",
                hard_min=0.0,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("critical_speed", "First critical speed.", "rpm", "n_1"),
            Output("second_critical_speed", "Second critical speed.", "rpm", "n_2"),
            Output("third_critical_speed", "Third critical speed.", "rpm", "n_3"),
            Output("speed_ratio", "Operating speed over the first critical speed.", "1", "n/n_1"),
            Output(
                "longest_length",
                "Length at which the first critical speed equals the operating speed; stay clearly below it.",
                "mm",
                "L_max",
            ),
            Output("natural_frequency", "First natural frequency in bending.", "Hz", "f_1"),
            Output("mass_per_length", "Mass per length.", "kg/m", "μ", intermediate=True),
            Output("eigenvalue", "First root of the characteristic equation.", "1", "λ_1", intermediate=True),
        ),
        formulas=(
            "I = π·(d⁴ − d_i⁴)/64, μ = ρ·π·(d² − d_i²)/4 + μ_a",
            "ω_i = λ_i²·√(E·I/(μ·L⁴)), n_i = 60·ω_i/(2π)",
            "sin λ = 0 (hinged, hinged)",
            "tan λ = tanh λ (clamped, hinged)",
            "cos λ·cosh λ = 1 (clamped, clamped)",
            "cos λ·cosh λ = −1 (cantilever)",
            "L_max = L·√(n_1/n)",
        ),
        assumptions=(
            "Slender shaft: shear deformation, rotary inertia and gyroscopic effect are ignored.",
            "Rigid supports, no axial force, no damping.",
        ),
        limitations=(
            "Disks, gears and flanges on the shaft lower the critical speed; see mechanical/M-2106.",
            "Real supports lie between hinged and clamped, and soft bearings lower the result.",
            "An axial compression, as in a screw drive, lowers the critical speed.",
        ),
        checks=(BORE_CHECK,),
        sources=(BEAM,),
        related=("mechanical/M-2104", "mechanical/M-2106", "mechanical/M-2005"),
        formula=_formula,
    )
)
