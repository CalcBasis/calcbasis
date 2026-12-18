"""mechanical/V-8401 — natural frequency of a straight heat exchanger tube span."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import TUBE_OD, TUBE_WALL

CALC_ID = "mechanical/V-8401"

# First-mode eigenvalue λ (f = λ²/(2π·L²)·√(E·I/m)) and Euler buckling constant K (F_cr = K²·E·I/L²).
SPANS = {
    "pinned_pinned": (math.pi, math.pi),
    "fixed_pinned": (3.926602, 4.493409),
    "fixed_fixed": (4.730041, 2.0 * math.pi),
}

BEAM = Source(
    title="Natural frequency of a uniform beam span (Euler-Bernoulli theory) with axial force and added mass, as "
    "applied to exchanger tubes in TEMA Standards, section 6 (flow-induced vibration), and GB/T 151 annex C",
    license_status="public_domain",
    note="f = λ²/(2π·L²)·√(E·I/m_e) with λ = π (both ends simply supported in baffles), 3.9266 (one end fixed "
    "in the tubesheet, the other in a baffle) and 4.7300 (both ends fixed); λ² = 9.870, 15.42 and 22.37. The "
    "effective mass per length is the tube metal, the fluid inside and the shell-side fluid displaced by the "
    "tube times an added mass coefficient. An axial force F changes the frequency by √(1 + F/F_cr) with the "
    "Euler load F_cr = K²·E·I/L² of the same span (K = π, 4.4934, 2π), exact for the simply supported span "
    "and a close approximation for the others. Checked against GB/T 151-2026 annex C, which was read: "
    "formula (C-7) is this frequency with the constant 35.3 for megapascals and metres, the mass is that of "
    "clause C.2.1, and the axial force factor is formula (C-13), whose K_r = 2π, π and 4.49 are the K above. "
    "The eigenvalues are the exact roots of the beam frequency equations; table C-2 prints 9.870, 15.434 and "
    "22.396 for a single span, and the exact 15.418 and 22.373 for two equal spans, which contain the same "
    "modes. TEMA was not read. The added mass coefficient rises with tighter pitch (figure C-5 of the annex) "
    "and is an input.",
)


def _formula(v, ctx):
    d_o, wall = v["tube_outside_diameter"] / 1e3, v["tube_wall_thickness"] / 1e3
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall of {wall * 1e3:g} mm leaves no bore in a tube of {d_o * 1e3:g} mm.",
            hint="tube_wall_thickness is one wall, not twice the wall.",
        )
    length = v["span_length"]
    lam, k_euler = SPANS[v["end_condition"]]
    inertia = math.pi / 64.0 * (d_o**4 - d_i**4)
    stiffness = v["elastic_modulus"] * 1e6 * inertia
    metal = v["metal_density"] * math.pi / 4.0 * (d_o * d_o - d_i * d_i)
    inside = v["tube_fluid_density"] * math.pi / 4.0 * d_i * d_i
    added = v["added_mass_coefficient"] * v["shell_fluid_density"] * math.pi / 4.0 * d_o * d_o
    mass = metal + inside + added
    frequency = lam * lam / (2.0 * math.pi * length * length) * math.sqrt(stiffness / mass)
    critical = k_euler * k_euler * stiffness / (length * length)
    force = 0.0 if v["axial_force"] is None else v["axial_force"] * 1e3
    ratio = 1.0 + force / critical
    if ratio <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the compressive force of {-force / 1e3:.4g} kN reaches "
            f"the Euler buckling load of the span, {critical / 1e3:.4g} kN. No result is returned.",
            hint="A buckled span has no natural frequency in this sense; shorten the span or reduce the force.",
        )
    factor = math.sqrt(ratio)
    if force < 0.0 and factor < 0.8:
        ctx.warn(
            "near_buckling",
            f"The compressive force is {-force / critical:.0%} of the Euler load of the span and lowers the "
            "frequency strongly.",
        )
    return {
        "natural_frequency": frequency * factor,
        "frequency_without_axial_force": frequency,
        "effective_mass_per_length": mass,
        "axial_force_factor": factor,
        "euler_load": critical / 1e3,
        "moment_of_inertia": inertia * 1e12,
        "frequency_constant": lam * lam,
    }


def _density(name: str, text: str, symbol: str, positive: bool) -> Param:
    return Param(name, text, unit="kg/m**3", symbol=symbol, hard_min=0.0, hard_min_exclusive=positive)


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a heat exchanger tube span",
        version="1.0.0",
        summary=(
            "First natural frequency of a straight tube span between baffles or between tubesheet and baffle, "
            "with the mass of the tube, the fluid inside and the added mass of the shell-side fluid, and the "
            "effect of an axial force; the starting point of a flow-induced vibration check."
        ),
        keywords=(
            "tube natural frequency",
            "tube vibration",
            "flow induced vibration",
            "unsupported span",
            "added mass",
            "baffle span frequency",
            "换热管固有频率",
            "换热管振动",
            "流体诱发振动",
            "无支承跨距",
            "附加质量",
        ),
        inputs=(
            TUBE_OD,
            TUBE_WALL,
            Param(
                "span_length",
                "Unsupported length of the span.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_condition",
                "pinned_pinned (span between two baffles), fixed_pinned (tubesheet to baffle) or fixed_fixed "
                "(tubesheet to tubesheet without baffle).",
                kind="choice",
                choices=tuple(SPANS),
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the tube material at the metal temperature.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _density("metal_density", "Density of the tube material.", "ρ_m", True),
            _density("tube_fluid_density", "Density of the fluid inside the tube (0 for an empty tube).", "ρ_i", False),
            _density(
                "shell_fluid_density",
                "Density of the shell-side fluid around the tube (0 to ignore it, as for a gas).",
                "ρ_o",
                False,
            ),
            Param(
                "added_mass_coefficient",
                "Added (hydrodynamic) mass coefficient of the shell-side fluid: 1 for a single tube in a large "
                "volume, rising to about 1.5 to 2 at the usual pitch ratios of a bundle. No default.",
                unit="1",
                symbol="C_m",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Axial force in the tube, tension positive (optional), from pressure and differential "
                "expansion (mechanical/V-8008).",
                unit="kN",
                symbol="F",
                required=False,
            ),
        ),
        outputs=(
            Output("natural_frequency", "First natural frequency of the span.", "Hz", "f_n"),
            Output("frequency_without_axial_force", "The same without the axial force.", "Hz", "f_0"),
            Output("effective_mass_per_length", "Tube, contents and added mass per metre.", "kg/m", "m_e"),
            Output("axial_force_factor", "√(1 + F/F_cr).", "1", "A_F", intermediate=True),
            Output("euler_load", "Euler buckling load of the span.", "kN", "F_cr", intermediate=True),
            Output("moment_of_inertia", "Second moment of area of the tube.", "mm**4", "I", intermediate=True),
            Output("frequency_constant", "λ² of the end condition.", "1", "λ²", intermediate=True),
        ),
        formulas=(
            "f_0 = λ²/(2π·L²)·√(E·I/m_e), λ² = 9.870 (pinned-pinned), 15.42 (fixed-pinned), 22.37 (fixed-fixed)",
            "m_e = ρ_m·π·(d_o² − d_i²)/4 + ρ_i·π·d_i²/4 + C_m·ρ_o·π·d_o²/4",
            "f_n = f_0·√(1 + F/F_cr), F_cr = K²·E·I/L², K = π, 4.493, 2π",
            "I = π·(d_o⁴ − d_i⁴)/64",
        ),
        assumptions=(
            "One straight span of a uniform tube; baffles act as simple supports, tubesheets as fixed ends.",
            "The neighbouring spans do not change the frequency (equal spans, or the longest span checked alone).",
        ),
        limitations=(
            "No U-bend spans, no multi-span continuous tube with unequal spans, no damping.",
            "This is the frequency only: vortex shedding, turbulent buffeting, fluid-elastic instability and "
            "acoustic resonance compare it with the flow and are separate checks.",
        ),
        sources=(BEAM,),
        related=("mechanical/V-8314", "mechanical/V-8008", "mechanical/V-9201", "mechanical/V-6305"),
        formula=_formula,
    )
)
