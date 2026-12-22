"""mechanical/M-5112 — compression spring of square or rectangular wire."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import exactly_one, positive
from ._spring import SAINT_VENANT, SHEAR_MODULUS, active, coil, rectangle

CALC_ID = "mechanical/M-5112"

IS_7906_6 = Source(
    title="IS 7906 (Part 6):1978, Helical compression springs — Design and calculations for springs made from rectangular "
    "section bar steel",
    publisher="Bureau of Indian Standards, 1979",
    license_status="cite_only",
    section="5",
    url="https://law.resource.org/pub/in/bis/S13/is.7906.6.1978.pdf",
    note="Based on DIN 2090:1971. The table of ε agrees with the Saint-Venant series used here within 0.2 %. The diagram of ψ "
    "is not reproduced. Clause 5.1 has lost the root sign in print; the worked example B uses it.",
)


def _formula(v, ctx):
    b, h, big_d, n = v["radial_side"], v["axial_side"], v["coil_diameter"], v["active_coils"]
    given = exactly_one(CALC_ID, v, "force", "deflection")
    if big_d <= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a coil of {big_d:g} mm cannot be wound from wire that is {b:g} mm wide.",
            hint="The mean coil diameter has to be larger than the radial side of the wire.",
        )
    w = big_d / b
    if w < 4.0 * (1.0 - 1e-9):
        ctx.warn("spring_index", f"The coil ratio D/b is {w:.3g}; the standard asks for at least 4.")
    constant, modulus = rectangle(b, h)
    stiff = 4.0 * v["shear_modulus"] * constant / (math.pi * big_d**3 * n)
    force = v["force"] if given == "force" else v["deflection"] * stiff
    root = math.sqrt(b * h)
    nominal = force * big_d / (2.0 * modulus)
    solid = (n + 2.0) * h
    result = {
        "spring_rate": stiff,
        "spring_force": force,
        "spring_deflection": force / stiff,
        "straight_bar_stress": nominal,
        "deflection_coefficient": math.pi * b**2 * h**2 / (4.0 * constant),
        "straight_stress_coefficient": b * h * root / (2.0 * modulus),
        "solid_length": solid,
        "coil_ratio": w,
    }
    psi = v["stress_coefficient"]
    if psi is not None:
        if psi < result["straight_stress_coefficient"] * 0.98:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: ψ = {psi:g} is below the value of a straight bar, "
                f"{result['straight_stress_coefficient']:.4g}.",
                hint="Read ψ from the diagram for the side ratio and the coil ratio D/b; it is never below the straight bar.",
            )
        result["shear_stress"] = psi * big_d * force / (b * h * root)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular wire compression spring",
        version="1.0.0",
        summary=(
            "Rate, deflection, shear stress and solid length of a helical compression spring of square or rectangular wire."
        ),
        keywords=(
            "rectangular wire spring",
            "square wire spring",
            "die spring",
            "flat wire spring",
            "DIN 2090",
            "矩形截面弹簧",
            "方钢丝弹簧",
            "扁钢丝弹簧",
            "模具弹簧",
        ),
        inputs=(
            positive("radial_side", "Side of the wire across the spring axis.", "mm", "b"),
            positive("axial_side", "Side of the wire along the spring axis.", "mm", "h"),
            coil(),
            active(),
            positive("force", "Force on the spring. Give this or deflection.", "N", "F", required=False),
            positive("deflection", "Deflection from the free length.", "mm", "s", required=False),
            SHEAR_MODULUS,
            positive(
                "stress_coefficient",
                "Coefficient ψ with the curvature, from the diagram in DIN 2090 or IS 7906 (Part 6) for the side ratio and D/b.",
                None,
                "ψ",
                required=False,
            ),
        ),
        outputs=(
            Output("spring_rate", "Force per deflection.", "N/mm", "R"),
            Output("spring_force", "Force.", "N", "F"),
            Output("spring_deflection", "Deflection.", "mm", "s"),
            Output("straight_bar_stress", "Shear stress as in a straight bar, without the curvature.", "MPa", "τ_0"),
            Output("shear_stress", "Shear stress with the coefficient ψ.", "MPa", "τ"),
            Output("solid_length", "Solid length with one closed coil at each end.", "mm", "L_c"),
            Output("deflection_coefficient", "Coefficient of the deflection.", "1", "ε"),
            Output("straight_stress_coefficient", "Coefficient ψ of a straight bar.", "1", "ψ_0"),
            Output("coil_ratio", "Coil diameter over the radial side.", "1", "w"),
        ),
        formulas=(
            "R = b²·h²·G/(ε·D³·n), ε = π·b²·h²/(4·J)",
            "τ_0 = F·D/(2·W_t), ψ_0 = b·h·√(b·h)/(2·W_t)",
            "τ = ψ·D·F/(b·h·√(b·h))",
            "L_c = (n + 2)·h, w = D/b",
        ),
        assumptions=(
            "Sharp corners; J and W_t come from the Saint-Venant series for the final section of the wire.",
            "Constant pitch and force along the axis.",
        ),
        limitations=(
            "Without ψ the stress is that of a straight bar. The real stress at the inside of the coil is higher.",
            "Bending the wire squeezes the inside of the section into a trapezium; use the sides of the finished section.",
        ),
        sources=(IS_7906_6, SAINT_VENANT),
        related=("mechanical/M-5101", "mechanical/M-5103"),
        formula=_formula,
    )
)
