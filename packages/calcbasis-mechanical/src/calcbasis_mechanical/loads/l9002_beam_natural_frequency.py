"""mechanical/L-9002 — natural frequency of a uniform beam with distributed and point mass."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._dynamics import derivation

CALC_ID = "mechanical/L-9002"

# support -> (stiffness coefficient of the point load, share of the beam mass that moves with it).
# The share is ∫(y/y_load)² dx/L of the deflection line under the point load.
POINT = {
    "cantilever": (3.0, 33.0 / 140.0),
    "simply_supported": (48.0, 17.0 / 35.0),
    "fixed_pinned": (768.0 / 7.0, 764.0 / 1715.0),
    "fixed_fixed": (192.0, 13.0 / 35.0),
}


def eigenvalue(supports: str, mode: int) -> float:
    """βL of a uniform beam: root of its characteristic equation."""
    if supports == "simply_supported":
        return mode * math.pi
    if supports == "cantilever":  # cos cosh = −1
        centre, function = (mode - 0.5) * math.pi, lambda x: math.cos(x) + 1.0 / math.cosh(x)
    elif supports == "fixed_fixed":  # cos cosh = 1
        centre, function = (mode + 0.5) * math.pi, lambda x: math.cos(x) - 1.0 / math.cosh(x)
    else:  # tan = tanh
        centre, function = (mode + 0.25) * math.pi, lambda x: math.sin(x) - math.cos(x) * math.tanh(x)
    low, high = centre - 0.5, centre + 0.5
    rising = function(high) > 0.0
    for _ in range(100):
        middle = 0.5 * (low + high)
        if (function(middle) > 0.0) == rising:
            high = middle
        else:
            low = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    supports, length, mode = v["supports"], v["length"], int(v["mode"])
    bending = v["elastic_modulus"] * 1e6 * v["second_moment"] * 1e-8  # N·m²
    beam, point = v["mass_per_length"], v["point_mass"]
    if beam == 0.0 and point == 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: both masses are zero.", hint="Give mass_per_length, point_mass or both."
        )
    out = {}
    if point == 0.0:
        root = eigenvalue(supports, mode)
        omega = (root / length) ** 2 * math.sqrt(bending / beam)
        out["eigenvalue"] = root
    else:
        if mode != 1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with a point mass only the first mode is given.",
                hint="Use mode 1, or a beam with distributed mass only.",
            )
        factor, share = POINT[supports]
        stiffness = factor * bending / length**3
        mass = point + share * beam * length
        omega = math.sqrt(stiffness / mass)
        out["equivalent_stiffness"] = stiffness
        out["equivalent_mass"] = mass
    return {
        "natural_frequency": omega / (2.0 * math.pi),
        "period": 2.0 * math.pi / omega,
        "angular_frequency": omega,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a beam or column with distributed and point mass",
        version="1.0.0",
        summary="Bending frequency of a uniform cantilever, simply supported, fixed-pinned or fixed-fixed member: exact modes 1 to 5 for distributed mass, and the first mode with a point mass at the tip or at midspan.",
        keywords=(
            "beam natural frequency",
            "cantilever natural frequency",
            "distributed mass",
            "point mass",
            "lumped mass",
            "mode shape",
            "梁的自振频率",
            "悬臂梁自振频率",
            "简支梁自振频率",
            "集中质量 分布质量 频率",
            "构件固有频率",
        ),
        inputs=(
            Param(
                "supports",
                "End conditions. The point mass is at the free end of a cantilever, at midspan otherwise.",
                kind="choice",
                choices=tuple(POINT),
            ),
            Param("length", "Length.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("elastic_modulus", "Elastic modulus.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "second_moment",
                "Second moment of area in the plane of vibration.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_per_length",
                "Mass per length, with everything that moves with the beam.",
                unit="kg/m",
                symbol="m_l",
                hard_min=0.0,
                default=0.0,
                default_reason="No distributed mass.",
            ),
            Param(
                "point_mass",
                "Point mass.",
                unit="kg",
                symbol="M",
                hard_min=0.0,
                default=0.0,
                default_reason="No point mass.",
            ),
            Param(
                "mode",
                "Mode number, for distributed mass only.",
                whole=True,
                symbol="n",
                hard_min=1.0,
                hard_max=5.0,
                default=1.0,
                default_reason="Fundamental mode.",
            ),
        ),
        outputs=(
            Output("natural_frequency", "Natural frequency.", "Hz", "f_n"),
            Output("period", "Natural period.", "s", "T"),
            Output("angular_frequency", "Angular frequency.", "rad/s", "ω_n"),
            Output("eigenvalue", "Root of the characteristic equation.", "1", "λ_n"),
            Output("equivalent_stiffness", "Stiffness at the point mass.", "N/m", "k"),
            Output("equivalent_mass", "Mass moving with the point mass.", "kg", "m_eq"),
        ),
        formulas=(
            "ω_n = (λ_n/L)² √(E I/m_l)",
            "cos λ cosh λ = −1 (cantilever), sin λ = 0 (simply supported), tan λ = tanh λ (fixed-pinned), cos λ cosh λ = 1 (fixed-fixed)",
            "with a point mass: ω_1 = √(k/m_eq), m_eq = M + c m_l L",
            "k = 3, 48, 768/7, 192 E I/L³; c = 33/140, 17/35, 764/1715, 13/35",
        ),
        assumptions=(
            "Slender elastic member; shear deformation, rotary inertia and damping are neglected.",
            "No axial force.",
        ),
        limitations=(
            "With a point mass the frequency is a Rayleigh estimate, slightly above the exact value: at most about 1.8 % when the point mass is small.",
            "Floors with composite beams and people: see mechanical/G-8101.",
        ),
        sources=(
            derivation(
                "Bending vibration of a uniform beam",
                "characteristic equations from E I y'''' = m ω² y with the end conditions, solved numerically; equivalent mass from the kinetic energy of the static deflection line under the point load.",
            ),
        ),
        related=(
            "mechanical/L-9001",
            "mechanical/L-9003",
            "mechanical/G-8101",
        ),
        formula=_formula,
    )
)
