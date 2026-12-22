"""mechanical/M-2314 — three-sided polygon shaft (P3G)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._drive import positive
from ._polygon import LOADS, POLYGON, TORSION, stresses, torsion

CALC_ID = "mechanical/M-2314"


def _formula(v, ctx):
    big, e = v["mean_diameter"], v["eccentricity"]
    r = big / 2.0
    if 8.0 * e >= r:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with an eccentricity of {e:g} mm the sides of the profile become hollow.",
            hint=f"Below {r / 8.0:.4g} mm the profile is round outwards everywhere.",
        )
    points = []
    for i in range(361):
        phi = math.pi / 3.0 * i / 360.0
        h, slope = r - e * math.cos(3.0 * phi), 3.0 * e * math.sin(3.0 * phi)
        x, y = h * math.cos(phi) - slope * math.sin(phi), h * math.sin(phi) + slope * math.cos(phi)
        points.append((math.hypot(x, y), math.atan2(y, x)))
    _, _, stiffness, steep = torsion(3, points, 6)
    area = math.pi * (r**2 - 4.0 * e**2)
    polar = _polar(r, e)
    out = {
        "pressure": 4e3 * v["torque"] / (3.0 * math.pi * e * big * v["length"]),
        "inner_diameter": big - 2.0 * e,
        "outer_diameter": big + 2.0 * e,
        "smallest_radius": r - 8.0 * e,
        "area": area,
    }
    stresses(v, ctx, out, polar, stiffness, steep, r + e)
    return out


def _polar(r: float, e: float) -> float:
    """∫ r² dA = ¼·∫ (h² + h'²)·h·(h + h'') dφ over the full turn; the sum over 24 steps is exact for this polynomial in cos 3φ, sin 3φ."""
    total = 0.0
    for i in range(24):
        u = 2.0 * math.pi * i / 24.0
        h, slope, rho = r - e * math.cos(u), 3.0 * e * math.sin(u), r + 8.0 * e * math.cos(u)
        total += (h**2 + slope**2) * h * rho
    return total * 2.0 * math.pi / 24.0 / 4.0


register(
    Calculation(
        id=CALC_ID,
        name="Three-sided polygon shaft (P3G)",
        version="1.0.0",
        summary="Pressure between shaft and hub, shaft stresses and dimensions of the three-sided profile of constant width.",
        keywords=(
            "polygon shaft",
            "P3G profile",
            "three-lobe shaft",
            "polygon connection",
            "constant width profile",
            "trilobe hub",
            "型面连接",
            "三边形轴",
            "多边形轴",
            "三棱型面",
            "等宽型面",
        ),
        inputs=(
            positive("mean_diameter", "Width of the profile, the same in every direction.", "mm", "d_1"),
            positive("eccentricity", "Eccentricity: a quarter of outer less inner diameter.", "mm", "e"),
            *LOADS,
        ),
        outputs=(
            Output("pressure", "Largest pressure on the profile.", "MPa", "p_max"),
            Output("shear_stress", "Largest shear stress of the shaft, in the middle of a side.", "MPa", "τ"),
            Output("bending_stress", "Largest bending stress of the shaft.", "MPa", "σ_b"),
            Output("equivalent_stress", "Equivalent stress, both largest values together.", "MPa", "σ_v"),
            Output("safety", "Safety of the shaft against yielding.", "1", "S"),
            Output("inner_diameter", "Diameter of the largest circle inside the profile.", "mm", "d_3"),
            Output("outer_diameter", "Diameter of the smallest circle around the profile.", "mm", "d_2"),
            Output("smallest_radius", "Smallest radius of the outline, at the corners.", "mm", "ρ_min"),
            Output("area", "Area of the section.", "mm**2", "A"),
            Output("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            Output("torsion_modulus", "Torque per shear stress.", "mm**3", "W_t"),
            Output("allowable_torque", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("length_needed", "Length for the allowable pressure.", "mm", "l_req"),
        ),
        formulas=(
            "R = d_1/2, h(φ) = R − e·cos 3φ, x = h·cos φ − h'·sin φ, y = h·sin φ + h'·cos φ",
            "d_3 = d_1 − 2·e, d_2 = d_1 + 2·e, ρ_min = R − 8·e, A = π·(R² − 4·e²)",
            "p = p_max·sin 3φ on the sides that press, T = l·∫p·h'·ds",
            "p_max = 4·T/(3·π·e·d_1·l)",
            "τ = T/W_t (torsion of the real section), σ_b = M_b·(R + e)/I, σ_v = √(σ_b² + 3·τ²)",
            "T_zul = T·p_zul/p_max, l_req = l·p_max/p_zul, S = R_e/σ_v",
        ),
        assumptions=(
            "Shaft and hub fit without clearance or interference, and there is no friction between them.",
            "The pressure grows in proportion to the approach of the surfaces and is even along the hub.",
        ),
        limitations=(
            "With clearance the contact shrinks towards the corners and the pressure is higher.",
            "The hub is spread by the corners; its hoop stress is not checked, so give it a thick wall.",
            "DIN 32711 was not read; the dimensions of its sizes have to be entered. Stress rise at the end of the hub is not included.",
        ),
        sources=(POLYGON, TORSION),
        related=("mechanical/M-2315", "mechanical/M-2316", "mechanical/M-2307"),
        formula=_formula,
    )
)
