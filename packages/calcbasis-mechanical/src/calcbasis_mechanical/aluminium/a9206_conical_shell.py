"""mechanical/A-9206 — buckling of conical shells (EN 1999-1-5)."""

from __future__ import annotations

from math import cos, pi, radians, sin, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, GAMMA_1, PROOF, bad, choice, load, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection
from ._shell_critical import ENDS, axial_critical, hoop_critical, shear_critical

CALC_ID = "mechanical/A-9206"


def _formula(v, ctx):
    small, large, t, proof = v["small_radius"], v["large_radius"], v["thickness"], v["proof_strength"]
    if small >= large:
        raise bad("The small radius is not below the large radius.", "Enter the radii at the two ends of the cone.")
    beta = radians(v["half_angle"])
    slant = (large - small) / sin(beta)
    ends = v["ends"]
    out = {"slant_length": slant}

    def strength(kind, critical, base):
        slender = sqrt(base / critical)
        dent, chi = imperfection(kind, v["buckling_class"], v["tolerance_class"], slender, proof)
        return dent * chi * base / v["gamma_m1"], chi

    axial = []
    for radius in (small, large):
        limit, chi = strength("axial", axial_critical(radius / cos(beta), t, slant, ends), proof)
        around = 2.0 * pi * radius * t * cos(beta)
        axial.append((limit * around / 1.0e3, limit, chi, v["axial_force"] * 1.0e3 / around))
    best = min(axial)
    out["axial_resistance"], out["axial_strength"], chi_x, out["axial_stress"] = best
    first = v["axial_force"] / best[0]

    second = large * (0.53 + 0.125 * beta) / sin(beta)
    if slant <= second:
        length, radius = slant, (0.55 * small + 0.45 * large) / cos(beta)
    else:
        length, radius = second, 0.71 * large * (1.0 - 0.1 * beta) / cos(beta)
    limit, chi_h = strength("hoop", hoop_critical(radius, t, length, ENDS[ends]), proof)
    out["equivalent_length"], out["equivalent_radius"] = length, radius
    out["hoop_strength"], out["pressure_resistance"] = limit, limit * t / radius * 1.0e3
    hoop = v["external_pressure"] / out["pressure_resistance"]

    rho = slant * sin(beta) / large
    radius = small * cos(beta) * (1.0 - rho**2.5) ** 0.4
    limit, chi_t = strength("shear", shear_critical(radius, t, slant), proof / sqrt(3.0))
    out["shear_strength"] = limit
    out["torsion_resistance"] = limit * 2.0 * pi * (radius * cos(beta)) ** 2 * t / 1.0e6
    shear = v["torsion"] / out["torsion_resistance"]

    total = first ** (1.25 + 0.75 * chi_x) + hoop ** (1.25 + 0.75 * chi_h) + shear ** (1.25 + 0.75 * chi_t)
    out["interaction"] = total - (chi_x * chi_h) ** 2 * first * hoop
    out["utilization"] = max(first, hoop, shear, out["interaction"])
    passes(ctx, out["utilization"], "The cone")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of conical aluminium shells (EN 1999-1-5)",
        version="1.0.1",
        summary=(
            "Resistance of a truncated aluminium cone to axial force, external pressure and torsion by the "
            "equivalent cylinders of Eurocode 9 part 1-5."
        ),
        keywords=(
            "conical shell buckling aluminium Eurocode 9",
            "aluminum cone hopper roof external pressure buckling",
            "equivalent cylinder truncated cone EN 1999-1-5 A.4",
            "铝锥壳 屈曲 等效圆柱",
            "EN 1999-1-5 圆锥壳 外压 轴压 扭转",
        ),
        inputs=(
            positive("small_radius", "Radius of the middle of the wall at the small end.", "mm", "r_1"),
            positive("large_radius", "Radius of the middle of the wall at the large end.", "mm", "r_2"),
            positive("half_angle", "Angle between the axis and the wall, up to 65°.", "deg", "β", hard_max=65.0),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            choice(
                "ends",
                ("Support of both ends, held round: bc1 also held along the wall, bc2 free to move along it."),
                "bc1_bc1",
                "bc2_bc2",
                default="bc2_bc2",
                default_reason="The weaker of the two cases.",
            ),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load(
                "axial_force", "Design compression along the axis.", "kN", "N_Ed", default=0.0, default_reason="None."
            ),
            load(
                "external_pressure",
                "Even design pressure from outside, or suction inside.",
                "kPa",
                "q_Ed",
                default=0.0,
                default_reason="Resistance only.",
            ),
            load("torsion", "Design torque about the axis.", "kN*m", "T_Ed", default=0.0, default_reason="None."),
        ),
        outputs=(
            Output("axial_resistance", "Largest axial force on its own.", "kN", "N_Rd"),
            Output("pressure_resistance", "Largest even external pressure on its own.", "kPa", "q_Rd"),
            Output("torsion_resistance", "Largest torque on its own.", "kN*m", "T_Rd"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("interaction", "Sum for the loads acting together.", "1", "U_i"),
            Output("axial_strength", "Design strength along the wall at the governing end.", "MPa", "σ_x,Rd"),
            Output("hoop_strength", "Design strength around the cone.", "MPa", "σ_θ,Rd"),
            Output("shear_strength", "Design shear strength.", "MPa", "τ_Rd"),
            Output("axial_stress", "Stress along the wall at the governing end.", "MPa", "σ_x,Ed"),
            Output("slant_length", "Length along the wall.", "mm", "L"),
            Output(
                "equivalent_length", "Length of the equivalent cylinder for pressure.", "mm", "l_e", intermediate=True
            ),
            Output(
                "equivalent_radius", "Radius of the equivalent cylinder for pressure.", "mm", "r_e", intermediate=True
            ),
        ),
        formulas=(
            "L = (r_2 − r_1)/sin β",
            "axial force: l_e = L, r_e = r/cos β at both ends; N_Rd = min(2·π·r·t·cos β·σ_x,Rd)",
            "pressure, short: l_e = L, r_e = (0.55·r_1 + 0.45·r_2)/cos β",
            "pressure, long: l_e = r_2·(0.53 + 0.125·β)/sin β < L, r_e = 0.71·r_2·(1 − 0.1·β)/cos β",
            "q_Rd = σ_θ,Rd·t/r_e",
            "torsion: l_e = L, r_e = r_1·cos β·(1 − ρ^2.5)^0.4, ρ = L·sin β/r_2",
            "T_Rd = τ_Rd·2·π·(r_e·cos β)²·t",
            "U_i = Σ u^(1.25 + 0.75·χ) − (χ_x·χ_θ)²·u_x·u_θ; σ_Rd = α·χ·f_o/γ_M1 as for cylinders",
        ),
        assumptions=(
            ("The cone has the same thickness everywhere and is cut off at both ends, which stay round."),
            ("The largest utilizations are combined even if they occur at different places, on the safe side."),
        ),
        limitations=(
            SHELL_NOTE,
            (
                "The code prints τ_cr of cylinders without the term √(1/ω). It is added here as in A-9203, because only "
                "with it does the value agree with the theory. The torsion resistance is lower with it."
            ),
            ("The force from the external pressure on an end cover is not added. Include it in the axial force."),
            "Shear from a sideways load needs its own check.",
            "A cone with a free edge is not covered.",
        ),
        sources=(en1999_5("A.4, table A.12, (A.43) and 6.2.3.3", "Equivalent cylinders for unstiffened cones."),),
        related=(
            "mechanical/A-9201",
            "mechanical/A-9202",
            "mechanical/A-9203",
            "mechanical/A-9208",
        ),
        formula=_formula,
    )
)
