"""mechanical/M-2315 — four-sided polygon shaft (P4C)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._drive import positive
from ._polygon import LOADS, POLYGON, TORSION, stresses, torsion
from ._strength import bisect

CALC_ID = "mechanical/M-2315"


def _formula(v, ctx):
    inner, outer, e = v["inner_diameter"], v["outer_diameter"], v["eccentricity"]
    r = inner / 2.0 + e
    if not inner < outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corners do not stand out over the sides.",
            hint="outer_diameter is the diameter over the rounded corners, inner_diameter that across the flat sides.",
        )

    def outline(phi: float) -> tuple[float, float, float]:
        return r - e * math.cos(4.0 * phi), 4.0 * e * math.sin(4.0 * phi), r + 15.0 * e * math.cos(4.0 * phi)

    # the side ends where it meets the circle of the corners, before its curvature turns over
    turn = math.acos(max(-1.0, -r / (15.0 * e))) / 4.0
    size = math.hypot(*outline(turn)[:2])
    if size <= outer / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the sides end at {2.0 * size:.5g} mm and do not reach the outer diameter of {outer:g} mm.",
            hint="Take a larger eccentricity or a smaller outer_diameter.",
        )
    end = bisect(lambda phi: math.hypot(*outline(phi)[:2]) - outer / 2.0, 0.0, turn)
    points, count = [], 400
    grip = 0.0
    for i in range(count + 1):
        phi = end * i / count
        h, slope, rho = outline(phi)
        x, y = h * math.cos(phi) - slope * math.sin(phi), h * math.sin(phi) + slope * math.cos(phi)
        points.append((math.hypot(x, y), math.atan2(y, x)))
        weight = (1.0 if i in (0, count) else 4.0 if i % 2 else 2.0) * end / count / 3.0
        grip += weight * slope**2 * rho
    corner = points[-1][1]
    points += [(outer / 2.0, corner + (math.pi / 4.0 - corner) * i / 100.0) for i in range(1, 101)]
    area, polar, stiffness, steep = torsion(4, points, 8)
    if area <= 0.0 or polar <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: these diameters and this eccentricity do not give a closed profile. No result is returned.",
            hint="Check inner_diameter, outer_diameter and eccentricity against DIN 32712.",
        )
    steepest = outline(min(end, math.pi / 8.0))[1]
    out = {
        "pressure": 1e3 * v["torque"] * steepest / (4.0 * grip * v["length"]),
        "side_length": 2.0 * outer / 2.0 * math.sin(corner),
        "corner_angle": math.degrees(math.pi / 2.0 - 2.0 * corner),
        "area": area,
    }
    stresses(v, ctx, out, polar, stiffness, steep, outer / 2.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Four-sided polygon shaft (P4C)",
        version="1.0.1",
        summary="Pressure between shaft and hub and shaft stresses of the four-sided profile with corners on a circle.",
        keywords=(
            "P4C profile",
            "four-sided polygon shaft",
            "square polygon connection",
            "sliding polygon hub",
            "four-lobe shaft",
            "polygon profile pressure",
            "四边形型面连接",
            "四边形轴",
            "四棱型面",
            "方形型面轴",
            "P4C 型面",
        ),
        inputs=(
            positive("inner_diameter", "Width across the sides, in the middle of two opposite sides.", "mm", "d_2"),
            positive("outer_diameter", "Diameter of the circle of the corners.", "mm", "d_1"),
            positive(
                "eccentricity", "Eccentricity of the profile grinding, which sets how round the sides are.", "mm", "e"
            ),
            *LOADS,
        ),
        outputs=(
            Output("pressure", "Largest pressure on the sides.", "MPa", "p_max"),
            Output("shear_stress", "Shear stress of the shaft in the middle of a side.", "MPa", "τ"),
            Output("bending_stress", "Largest bending stress of the shaft.", "MPa", "σ_b"),
            Output("equivalent_stress", "Equivalent stress, both largest values together.", "MPa", "σ_v"),
            Output("safety", "Safety of the shaft against yielding.", "1", "S"),
            Output("side_length", "Straight distance between the ends of one side.", "mm", "s"),
            Output("corner_angle", "Angle of one rounded corner, seen from the centre.", "deg", "γ"),
            Output("area", "Area of the section.", "mm**2", "A"),
            Output("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            Output("torsion_modulus", "Torque per shear stress.", "mm**3", "W_t"),
            Output("allowable_torque", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("length_needed", "Length for the allowable pressure.", "mm", "l_req"),
        ),
        formulas=(
            "R = d_2/2 + e, h(φ) = R − e·cos 4φ, x = h·cos φ − h'·sin φ, y = h·sin φ + h'·cos φ",
            "h² + h'² = d_1²/4 at the end φ_e of a side",
            "p = p_max·h'(φ)/max(h') on one half of every side, T = 4·l·∫p·h'·(h + h'')·dφ from 0 to φ_e",
            "p_max = T·max(h')/{4·l·∫h'²·(h + h'')·dφ}",
            "τ = T/W_t (torsion of the real section), σ_b = M_b·d_1/(2·I), σ_v = √(σ_b² + 3·τ²)",
            "T_zul = T·p_zul/p_max, l_req = l·p_max/p_zul, S = R_e/σ_v",
        ),
        assumptions=(
            "Shaft and hub fit without clearance or interference, and there is no friction between them.",
            "The pressure grows in proportion to the approach of the surfaces and is even along the hub. The corners do not touch.",
        ),
        limitations=(
            "With clearance, which a sliding hub needs, only the ends of the sides touch and the pressure is higher.",
            "The hoop stress of the hub is not checked.",
            "DIN 32712 was not read; the dimensions of its sizes have to be entered. Stress rise at the end of the hub is not included.",
        ),
        sources=(POLYGON, TORSION),
        related=("mechanical/M-2314", "mechanical/M-2316", "mechanical/M-2307"),
        formula=_formula,
    )
)
