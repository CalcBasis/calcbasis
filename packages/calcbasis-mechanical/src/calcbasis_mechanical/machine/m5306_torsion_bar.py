"""mechanical/M-5306 — torsion bar spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import SAINT_VENANT, rectangle

CALC_ID = "mechanical/M-5306"

FUCHS = Source(
    title="H. O. Fuchs, Minimum-Weight Springs (NASA CR, N69-02474)",
    publisher="NASA, 1968",
    license_status="cite_only",
    url="https://ntrs.nasa.gov/citations/19690002474",
    note="Read for the stored energy of torsion bars of round, hollow and rectangular section.",
)
BAR = Source(
    title="Torsion of a straight bar",
    license_status="own_derivation",
    note="Round and hollow bars: J = π·(d⁴ − d_i⁴)/32 and W_t = 2·J/d. The force across the end of a lever with the length a "
    "is M/a, and the end moves by a·φ.",
)


def _need(v, *names):
    missing = [name for name in names if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: section = {v['section']} also needs {' and '.join(missing)}.",
            hint="round and hollow use diameter (and bore); rectangular uses long_side and short_side.",
        )


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "moment", "angle")
    if v["section"] == "rectangular":
        _need(v, "long_side", "short_side")
        big, small = v["long_side"], v["short_side"]
        if big < small:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: long_side ({big:g} mm) is shorter than short_side ({small:g} mm).",
                hint="Swap the two sides.",
            )
        constant, modulus = rectangle(big, small)
        area = big * small
    else:
        _need(v, *(("diameter", "bore") if v["section"] == "hollow" else ("diameter",)))
        d = v["diameter"]
        inner = v["bore"] if v["section"] == "hollow" else 0.0
        if inner >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bore of {inner:g} mm is not smaller than the diameter of {d:g} mm.",
                hint="Give the outer diameter as diameter and the hole as bore.",
            )
        constant = math.pi * (d**4 - inner**4) / 32.0
        modulus = 2.0 * constant / d
        area = math.pi * (d**2 - inner**2) / 4.0
    length = v["length"]
    stiff = v["shear_modulus"] * constant / length  # N·mm per radian
    moment = v["moment"] * 1000.0 if given == "moment" else math.radians(v["angle"]) * stiff
    twist = moment / stiff
    stress = moment / modulus
    energy = moment * twist / 2000.0
    mass = v["density"] * area * length * 1e-9
    result = {
        "bar_rate": math.radians(stiff) / 1000.0,
        "bar_moment": moment / 1000.0,
        "twist_angle": math.degrees(twist),
        "shear_stress": stress,
        "torsion_constant": constant,
        "energy": energy,
        "bar_mass": mass,
        "energy_per_mass": energy / mass,
    }
    if v["lever_length"] is not None:
        result["lever_force"] = moment / v["lever_length"]
        result["wheel_rate"] = stiff / v["lever_length"] ** 2
    limit = v["allowable_stress"]
    if limit is not None:
        result["utilization"] = 100.0 * stress / limit
        if stress > limit * (1.0 + 1e-9):
            ctx.warn("stress_too_high", f"The shear stress of {stress:.4g} MPa is above the allowable {limit:g} MPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion bar spring",
        version="1.0.0",
        summary=(
            "Angular rate, twist, shear stress and stored energy of a round, hollow or rectangular torsion bar, and the rate at "
            "the end of its lever."
        ),
        keywords=(
            "torsion bar",
            "torsion bar suspension",
            "stabilizer bar",
            "anti-roll bar",
            "扭杆弹簧",
            "扭杆",
            "稳定杆",
        ),
        inputs=(
            Param(
                "section",
                "Section of the bar.",
                kind="choice",
                choices=("round", "hollow", "rectangular"),
                default="round",
                default_reason="the usual bar",
            ),
            positive("diameter", "Outer diameter of a round or hollow bar.", "mm", "d", required=False),
            positive("bore", "Bore of a hollow bar.", "mm", "d_i", required=False),
            positive("long_side", "Long side of a rectangular bar.", "mm", "b", required=False),
            positive("short_side", "Short side of a rectangular bar.", "mm", "h", required=False),
            positive("length", "Length of the bar that twists, between its heads.", "mm", "l"),
            positive("moment", "Moment about the bar. Give this or angle.", "N*m", "M", required=False),
            positive("angle", "Twist angle.", "deg", "φ", required=False),
            positive("lever_length", "Length of the lever at the end of the bar.", "mm", "a", required=False),
            positive(
                "shear_modulus",
                "Shear modulus of the bar.",
                "MPa",
                "G",
                required=False,
                default=78500.0,
                default_reason="hot rolled spring steel",
            ),
            positive(
                "density",
                "Density of the bar.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="spring steel",
            ),
            positive("allowable_stress", "Allowable shear stress.", "MPa", "τ_zul", required=False),
        ),
        outputs=(
            Output("bar_rate", "Moment per degree.", "N*m/deg", "R_φ"),
            Output("bar_moment", "Moment.", "N*m", "M"),
            Output("twist_angle", "Twist angle.", "deg", "φ"),
            Output("shear_stress", "Largest shear stress in the bar.", "MPa", "τ"),
            Output("utilization", "Shear stress over the allowable one.", "percent", "U"),
            Output("lever_force", "Force across the end of the lever.", "N", "F"),
            Output("wheel_rate", "Rate at the end of the lever for small angles.", "N/mm", "R_a"),
            Output("energy", "Work stored in the bar.", "J", "W"),
            Output("bar_mass", "Mass of the twisting length.", "kg", "m"),
            Output("energy_per_mass", "Stored work per mass.", "J/kg", "e"),
            Output("torsion_constant", "Torsion constant of the section.", "mm**4", "J"),
        ),
        formulas=(
            "round, hollow: J = π·(d⁴ − d_i⁴)/32, W_t = 2·J/d",
            "rectangular: J and W_t from the Saint-Venant series",
            "R_φ = G·J/l, φ = M/R_φ, τ = M/W_t",
            "F = M/a, R_a = R_φ/a² (φ in radians)",
            "W = M·φ/2, m = ρ·A·l, e = W/m",
        ),
        assumptions=("Straight bar with a constant section and heads that hold it firmly.",),
        limitations=(
            "The fillets to the heads twist a little too; add their equivalent length to l.",
            "The lever rate holds near the position where the force is square to the lever.",
            "Bending of the bar by the lever force is not included; it needs a bearing beside the lever.",
        ),
        sources=(BAR, SAINT_VENANT, FUCHS),
        related=("mechanical/M-5301",),
        formula=_formula,
    )
)
