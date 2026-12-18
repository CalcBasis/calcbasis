"""mechanical/V-6303 — wind force on a vertical cylindrical vessel or section of it (EN 1991-1-4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6303"
AIR_VISCOSITY = 15e-6  # m²/s, clause 7.9.1 (1)
ROUGHNESS_FLOOR, ROUGHNESS_LIMIT = 1e-5, 1e-2  # k/b range of figure 7.28
REYNOLDS_LOW, REYNOLDS_HIGH = 1e5, 1e7  # range of figure 7.28
SLENDERNESS_CAP = 70.0  # table 7.16
# End-effect factor of a solid body (solidity ratio 1) read from figure 7.36: straight lines on a log scale.
END_EFFECT_POINTS = ((1.0, 0.60), (10.0, 0.70), (70.0, 0.915))

EN1991_1_4 = Source(
    title="EN 1991-1-4:2005+A1:2010, Eurocode 1: Actions on structures, Part 1-4: Wind actions: clause 5.3, "
    "clause 6.2, clause 7.9 (circular cylinders) with figure 7.28, and clause 7.13 with table 7.16 and "
    "figure 7.36",
    publisher="CEN",
    license_status="method_cited",
    note="Read from the standard (the BS EN print with corrigendum and amendment A1): the wind force F_w = "
    "c_s c_d · c_f · q_p(z_e) · A_ref (5.3); the Reynolds number from the peak velocity √(2 q_p/ρ) and a "
    "kinematic viscosity of 15·10⁻⁶ m²/s (7.15); c_f = c_f,0 · ψ_λ (7.19) with the two expressions printed on "
    "figure 7.28 and its plateaus of 1.2 and 0.4; A_ref = ℓ·b (7.20); the effective slenderness of a circular "
    "cylinder standing on the ground (table 7.16). Our reading: between lengths of 15 m and 50 m the "
    "multiplier of ℓ/b is interpolated linearly from 1.0 to 0.7. Figure 7.36 gives the end-effect factor as "
    "a curve only; for a solid body it is two straight lines on a logarithmic scale, read here as 0.60 at "
    "λ = 1, 0.70 at λ = 10 and 0.915 at λ = 70, good to about 0.005. The figure is called indicative by the "
    "standard and a National Annex may replace it; no National Annex was read. The structural factor is an "
    "input: clause 6.2 allows 1 for a circular chimney lower than 60 m and lower than 6.5 times its "
    "diameter, otherwise it comes from clause 6.3. The peak velocity pressure is an input (see L-3005). No "
    "published worked example was found; the verification cases are separate arithmetic.",
)


def base_force_coefficient(reynolds: float, relative_roughness: float) -> float:
    """c_f,0 of figure 7.28 for a cylinder without free-end flow."""
    x = reynolds / 1e6
    smooth = 0.11 / x**1.4
    denominator = 1.0 + 0.4 * math.log10(x)
    rough = 1.2 + 0.18 * math.log10(10.0 * relative_roughness) / denominator if denominator > 0.0 else 0.0
    return min(1.2, max(smooth, rough, 0.4))


def effective_slenderness(length: float, diameter: float) -> float:
    """Table 7.16, circular cylinder on the ground; lengths in metres."""
    if length >= 50.0:
        factor = 0.7
    elif length < 15.0:
        factor = 1.0
    else:
        factor = 1.0 - 0.3 * (length - 15.0) / 35.0
    return min(factor * length / diameter, SLENDERNESS_CAP)


def end_effect_factor(slenderness: float) -> float:
    """ψ_λ of figure 7.36 for a solid body, 1 ≤ λ ≤ 70."""
    points = END_EFFECT_POINTS
    for (l0, p0), (l1, p1) in zip(points, points[1:], strict=False):
        if slenderness <= l1:
            return p0 + (p1 - p0) * math.log10(slenderness / l0) / math.log10(l1 / l0)
    return points[-1][1]


def _formula(v, ctx):
    diameter = v["diameter"] / 1000.0  # m
    length = v["total_length"]
    section = v["section_length"] if v["section_length"] is not None else length
    if length < diameter:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the length ({length:g} m) is below the diameter "
            f"({diameter:g} m); table 7.16 of the standard covers cylinders at least as long as their diameter.",
            hint="For a squat vessel use the pressure coefficients of the standard instead.",
        )
    if section > length * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the section length ({section:g} m) is above the total "
            f"length ({length:g} m).",
            hint="The section is a part of the vessel.",
        )
    relative = v["surface_roughness"] / v["diameter"]
    if relative > ROUGHNESS_LIMIT * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the relative roughness k/b = {relative:.3g} is above "
            "0.01, the roughest curve of figure 7.28.",
            hint="Check the roughness; the figure covers k/b up to 0.01.",
        )
    used = max(relative, ROUGHNESS_FLOOR)
    pressure = v["peak_velocity_pressure"]
    velocity = math.sqrt(2.0 * pressure / v["air_density"])
    reynolds = diameter * velocity / AIR_VISCOSITY
    if not REYNOLDS_LOW <= reynolds <= REYNOLDS_HIGH:
        ctx.warn(
            "reynolds_outside_figure",
            f"The Reynolds number {reynolds:.3g} is outside 1e5 to 1e7, the range drawn in figure 7.28; the "
            "expressions printed on the figure were used beyond it.",
        )
    base = base_force_coefficient(reynolds, used)
    slenderness = effective_slenderness(length, diameter)
    end_effect = end_effect_factor(slenderness)
    coefficient = base * end_effect
    per_length = v["structural_factor"] * coefficient * pressure * diameter
    return {
        "wind_force": per_length * section,
        "force_per_length": per_length,
        "force_coefficient": coefficient,
        "base_force_coefficient": base,
        "end_effect_factor": end_effect,
        "effective_slenderness": slenderness,
        "reynolds_number": reynolds,
        "peak_velocity": velocity,
        "relative_roughness": used,
    }


def _positive(name: str, text: str, unit: str, symbol: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on a vertical cylindrical vessel (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Force coefficient of a circular cylinder from the Reynolds number, surface roughness and "
            "slenderness, and the wind force on a vertical vessel, column or stack or on one section of it, to "
            "EN 1991-1-4 clauses 5.3, 7.9 and 7.13."
        ),
        keywords=(
            "wind force",
            "wind load",
            "force coefficient",
            "circular cylinder",
            "Eurocode wind",
            "EN 1991-1-4",
            "end-effect factor",
            "column wind load",
            "欧标风载",
            "欧洲规范风荷载",
            "圆柱体力系数",
            "塔器风载",
            "立式容器风力",
        ),
        inputs=(
            _positive(
                "diameter",
                "Outside diameter of the vessel or section, insulation and cladding included.",
                "mm",
                "b",
            ),
            _positive(
                "total_length",
                "Length of the whole cylinder above the ground, for the slenderness.",
                "m",
                "ℓ",
            ),
            Param(
                "section_length",
                "Length of the section the force is wanted for; the whole cylinder if left out.",
                unit="m",
                symbol="ℓ_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _positive(
                "peak_velocity_pressure",
                "Peak velocity pressure at the reference height, the top of the section (L-3005).",
                "Pa",
                "q_p",
            ),
            _positive(
                "surface_roughness",
                "Equivalent surface roughness from table 7.13 of the standard, for example fine paint 0.006 mm, "
                "spray paint 0.02 mm, bright steel 0.05 mm, galvanised steel 0.2 mm, rust 2 mm. No default.",
                "mm",
                "k",
            ),
            _positive(
                "structural_factor",
                "Structural factor c_s·c_d of clause 6: 1 where clause 6.2 allows it, otherwise from clause 6.3. "
                "No default.",
                "1",
                "c_s·c_d",
            ),
            _positive(
                "air_density",
                "Air density; 1.25 kg/m³ is the value the standard recommends.",
                "kg/m**3",
                "ρ",
                default=1.25,
                default_reason="Recommended value of EN 1991-1-4 clause 4.5.",
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force on the section.", "N", "F_w"),
            Output("force_per_length", "Wind force per unit length.", "N/m", "f_w"),
            Output("force_coefficient", "Force coefficient with the end effect.", "1", "c_f"),
            Output("base_force_coefficient", "Force coefficient without free-end flow.", "1", "c_f,0"),
            Output("end_effect_factor", "End-effect factor.", "1", "ψ_λ"),
            Output("effective_slenderness", "Effective slenderness.", "1", "λ"),
            Output("reynolds_number", "Reynolds number at the peak velocity.", "1", "Re"),
            Output("peak_velocity", "Peak wind velocity from the velocity pressure.", "m/s", "v", intermediate=True),
            Output(
                "relative_roughness",
                "Relative roughness used, not below 1e-5.",
                "1",
                "k/b",
                intermediate=True,
            ),
        ),
        formulas=(
            "v = √(2·q_p/ρ);   Re = b·v/ν,   ν = 15·10⁻⁶ m²/s",
            "c_f,0 = min{1.2, max[0.11/(Re/10⁶)^1.4, 1.2 + 0.18·log(10·k/b)/(1 + 0.4·log(Re/10⁶)), 0.4]},   k/b ≥ 10⁻⁵",
            "λ = min(κ·ℓ/b, 70),   κ = 1 for ℓ < 15 m, 0.7 for ℓ ≥ 50 m, linear between",
            "ψ_λ = 0.60 + 0.10·log λ (λ ≤ 10);   ψ_λ = 0.70 + 0.215·log(λ/10)/log 7 (10 < λ ≤ 70)",
            "c_f = c_f,0·ψ_λ;   F_w = c_s·c_d·c_f·q_p·ℓ_s·b",
        ),
        assumptions=(
            "A single cylinder standing on the ground with a free top, wind normal to its axis.",
            "The end-effect factor is the indicative curve of the standard for a solid body.",
        ),
        limitations=(
            "Platforms, ladders, piping and other attachments are not included; add them as extra width or "
            "separate forces.",
            "Cylinders in a row closer than 30 diameters, a cylinder near a wall and vortex shedding are not covered.",
            "Relative roughness up to 0.01. A National Annex may change the coefficients; none is applied.",
        ),
        sources=(EN1991_1_4,),
        related=("mechanical/L-3005", "mechanical/V-6304", "mechanical/V-6306", "mechanical/V-6301"),
        formula=_formula,
    )
)
