"""mechanical/V-3305 — classical axial buckling stress of a thin cylinder and the NASA SP-8007 knockdown."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-3305"
CASES = ("axial_compression", "bending")
REDUCTION = {"axial_compression": 0.901, "bending": 0.731}

CLASSICAL = Source(
    title="Classical buckling stress of a thin circular cylinder under axial compression (Lorenz 1908, "
    "Timoshenko 1910, Southwell 1914; Timoshenko and Gere, Theory of Elastic Stability, chapter 11)",
    license_status="public_domain",
    note="σ_cl = E·t/(r·√(3·(1 − ν²))), about 0.605·E·t/r for ν = 0.3, for a perfect, moderately long, "
    "simply supported elastic cylinder. Real cylinders buckle far below it because of shape imperfections.",
)
SP8007 = Source(
    title="NASA SP-8007, Buckling of Thin-Walled Circular Cylinders (1965, revised 1968; revision 2 of 2020 "
    "as NASA/SP-8007-2020/REV 2), section 4.1",
    license_status="public_domain",
    note="Lower-bound correlation (knockdown) factor for unstiffened isotropic cylinders: "
    "γ = 1 − 0.901·(1 − e^(−φ)) in axial compression with φ = (1/16)·√(r/t), for r/t below 1500, to be used "
    "with caution for L/r above 5; the classical stress is multiplied by γ. These statements were read on "
    "2026-12-17 in the 2020 revision on the NASA Technical Reports Server (equations 7 to 10). The bending "
    "factor γ = 1 − 0.731·(1 − e^(−φ)), with the same φ, was first written from memory and checked on 2026-12-22 "
    "in the 1968 revision (section 4.2.2, equations 9 and 10, page 7), which also cautions against r/t above "
    "1500. The "
    "short-cylinder buckling coefficient (curvature parameter γ·Z below 2.85) is not implemented.",
)


def knockdown(radius_to_thickness: float, load_case: str = "axial_compression") -> float:
    phi = math.sqrt(radius_to_thickness) / 16.0
    return 1.0 - REDUCTION[load_case] * (1.0 - math.exp(-phi))


def _formula(v, ctx):
    r, t, nu = v["mean_radius"], v["thickness"], v["poisson_ratio"]
    e = v["elastic_modulus"] * 1e3
    if t >= 2.0 * r:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than twice the mean radius ({r:g} mm), so the inside "
            "radius would be zero or negative. No result is returned.",
            hint="Check the units, and whether a diameter was given as the radius.",
        )
    ratio = r / t
    if ratio >= 1500.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: r/t = {ratio:.4g}; the SP-8007 correlation is given for r/t below 1500.",
            hint="Thinner shells need test data or an analysis with measured imperfections.",
        )
    case = v["load_case"]
    classical = e * t / (r * math.sqrt(3.0 * (1.0 - nu * nu)))
    phi = math.sqrt(ratio) / 16.0
    gamma = knockdown(ratio, case)
    design = gamma * classical
    out = {
        "buckling_stress": design,
        "classical_stress": classical,
        "knockdown_factor": gamma,
        "imperfection_parameter": phi,
        "radius_to_thickness": ratio,
    }
    if case == "axial_compression":
        out["buckling_force"] = design * 2.0 * math.pi * r * t / 1e3
    else:
        out["buckling_moment"] = design * math.pi * r * r * t / 1e6
    if ratio < 20.0:
        ctx.warn(
            "thick_shell",
            f"r/t = {ratio:.3g}: so thick a cylinder yields or buckles as a column long before it buckles "
            "elastically as a shell.",
        )
    length = v["length"]
    if length is not None:
        z = length * length / (r * t) * math.sqrt(1.0 - nu * nu)
        out["curvature_parameter"] = z
        if gamma * z < 2.85:
            ctx.warn(
                "short_cylinder",
                f"γ·Z = {gamma * z:.3g} is below 2.85: the cylinder is short, the ends stiffen it and the "
                "buckling stress is higher than the value returned (the short-cylinder coefficient is not "
                "implemented).",
            )
        if length / r > 5.0:
            ctx.warn(
                "long_cylinder",
                f"L/r = {length / r:.3g} is above 5: SP-8007 asks for caution, since the correlation was not "
                "verified by tests in that range. Check column buckling of the cylinder as a whole as well.",
            )
    yield_strength = v["yield_strength"]
    if yield_strength is not None and design > 0.5 * yield_strength:
        ctx.warn(
            "inelastic_range",
            f"The buckling stress {design:.4g} MPa is above half the yield strength {yield_strength:.4g} MPa: "
            "buckling is not elastic and the result is too high. Use a plasticity reduction or a code rule.",
        )
    applied = v["applied_stress"]
    if applied is not None:
        out["utilisation"] = applied / design
        if applied > design:
            ctx.warn(
                "buckling_predicted",
                f"The applied stress {applied:.4g} MPa exceeds the buckling stress {design:.4g} MPa, before "
                "any safety factor.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial buckling of a thin cylinder: classical stress and knockdown factor",
        version="1.1.0",
        summary=(
            "Classical elastic buckling stress of a thin unstiffened cylinder under axial compression or "
            "bending, the NASA SP-8007 lower-bound knockdown factor for imperfections, and the resulting "
            "buckling stress, axial force or bending moment, without a safety factor."
        ),
        keywords=(
            "axial buckling",
            "cylinder buckling",
            "knockdown factor",
            "classical buckling stress",
            "SP-8007",
            "shell buckling axial compression",
            "bending buckling",
            "轴压屈曲",
            "轴向压缩失稳",
            "折减系数",
            "经典屈曲应力",
            "圆筒轴压稳定",
        ),
        inputs=(
            Param(
                "load_case",
                "axial_compression (uniform compression around the circumference) or bending (compression "
                "on one side only, which imperfections affect less).",
                kind="choice",
                choices=CASES,
            ),
            Param(
                "mean_radius",
                "Radius of the middle surface of the wall.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Wall thickness (corroded, less mill tolerance).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "length",
                "Unsupported length between rings or ends (optional; used to flag short and long cylinders).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength at temperature (optional; used to flag buckling outside the elastic range).",
                unit="MPa",
                symbol="R_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "applied_stress",
                "Largest axial compressive membrane stress in the wall from the loads (optional).",
                unit="MPa",
                symbol="σ_x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("buckling_stress", "Buckling stress with the knockdown factor, no safety factor.", "MPa", "σ_cr"),
            Output("classical_stress", "Classical buckling stress of the perfect cylinder.", "MPa", "σ_cl"),
            Output("knockdown_factor", "Knockdown (correlation) factor.", "", "γ"),
            Output("buckling_force", "Axial force at buckling (axial compression).", "kN", "F_cr"),
            Output("buckling_moment", "Bending moment at buckling (bending).", "kN*m", "M_cr"),
            Output("utilisation", "Applied stress over buckling stress.", "", "σ_x/σ_cr"),
            Output("imperfection_parameter", "φ = √(r/t)/16.", "", "φ", intermediate=True),
            Output("radius_to_thickness", "r/t.", "", "r/t", intermediate=True),
            Output("curvature_parameter", "Z = L²·√(1 − ν²)/(r·t).", "", "Z", intermediate=True),
        ),
        formulas=(
            "σ_cl = E·t/(r·√(3·(1 − ν²)))",
            "φ = √(r/t)/16;  γ = 1 − 0.901·(1 − e^(−φ)) in axial compression, 1 − 0.731·(1 − e^(−φ)) in bending",
            "σ_cr = γ·σ_cl",
            "F_cr = 2·π·r·t·σ_cr;  M_cr = π·r²·t·σ_cr",
        ),
        assumptions=(
            "Unstiffened isotropic cylinder of constant thickness, elastic at buckling, moderately long, with "
            "ends held circular.",
            "No internal pressure (which raises the knockdown factor) and no external pressure or shear "
            "(which lower the capacity and need an interaction check).",
        ),
        limitations=(
            "No safety factor is applied and no pressure vessel code check is made: ASME VIII-1 UG-23(b), "
            "EN 13445-3 clause 16.14 and GB/T 150 have their own allowable compressive stresses.",
            "Not for stiffened, sandwich or composite cylinders, for r/t of 1500 or more, or for buckling "
            "beyond the elastic range.",
        ),
        sources=(CLASSICAL, SP8007),
        related=("mechanical/V-3013", "mechanical/V-6101", "mechanical/P-220"),
        formula=_formula,
    )
)
