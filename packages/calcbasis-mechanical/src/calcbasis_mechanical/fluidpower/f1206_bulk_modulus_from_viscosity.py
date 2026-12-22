"""mechanical/F-1206 — bulk modulus of a mineral oil from its viscosity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

SONG_BULK = Source(
    title="Fluid bulk modulus: a literature survey",
    publisher="H. Gholizadeh, R. Burton and G. Schoenau, International Journal of Fluid Power 12 (2011)",
    license_status="method_cited",
    year=2011,
    section="Correlations of Song et al. and of Klaus and O'Brien",
    url="https://journals.riverpublishers.com/index.php/IJFP/article/download/430/211/1087",
    note="Read for the correlation of Song et al. for the isothermal secant modulus of mineral oils (0.3766, 0.3307 and "
    "0.2766; slope 5.851 - 0.01382·t), stated to hold within 3.7 % up to 140 MPa, and for the slope 5.30 of Klaus and "
    "O'Brien. The papers of these authors themselves were not read.",
)
GHOLIZADEH_THESIS = Source(
    title="Modeling and experimental evaluation of the effective bulk modulus for a mixture of hydraulic oil and air",
    publisher="H. Gholizadeh, University of Saskatchewan (thesis)",
    license_status="method_cited",
    url="https://core.ac.uk/download/226156434.pdf",
    note="Read as a second copy of the same correlation, to check its numbers. It prints 7.3 % in place of 3.7 % for the accuracy.",
)

CALC_ID = "mechanical/F-1206"


def _formula(v, ctx):
    p = v["pressure"] / 10.0  # MPa
    zero = 1000.0 * 10.0 ** (0.3766 * math.log10(v["kinematic_viscosity"]) ** 0.3307 - 0.2766)
    slope = 5.851 - 0.01382 * v["temperature"]
    secant = zero + slope * p
    if p >= secant:
        raise CalcError("out_of_scope", f"{CALC_ID}: no result at this pressure.", hint="Lower the pressure.")
    tangent = secant * (secant - p) / zero
    out = {
        "secant_modulus": secant,
        "tangent_modulus": tangent,
        "isentropic_tangent_modulus": v["heat_capacity_ratio"] * tangent,
        "zero_pressure_modulus": zero,
        "pressure_slope": slope,
        "volume_reduction": p / secant,
    }
    if v["density"] is not None:
        out["density_under_pressure"] = v["density"] / (1.0 - p / secant)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bulk modulus of a mineral oil estimated from its viscosity",
        version="1.0.0",
        summary=(
            "Estimates the bulk modulus of a mineral hydraulic oil at any pressure and temperature when only its "
            "viscosity is known: isothermal secant and tangent values and the isentropic one for fast changes, "
            "with the loss of volume under pressure."
        ),
        keywords=(
            "estimate bulk modulus mineral oil",
            "bulk modulus from viscosity",
            "oil compressibility correlation temperature pressure",
            "Song correlation bulk modulus",
            "Klaus O'Brien bulk modulus",
            "体积弹性模量 估算",
            "矿物油 弹性模量 经验式",
            "由粘度求弹性模量",
            "油液压缩性 经验公式",
            "液压油 体积模量 温度 压力",
        ),
        inputs=(
            Param(
                "kinematic_viscosity",
                "Kinematic viscosity of the oil at the temperature below, without pressure.",
                unit="mm**2/s",
                symbol="ν",
                hard_min=1.0,
                soft_min=2.0,
                soft_max=1000.0,
                range_reason="viscosities of usual oils",
            ),
            Param(
                "temperature",
                "Temperature of the oil.",
                unit="degC",
                symbol="t",
                hard_min=-40.0,
                hard_max=200.0,
                soft_min=0.0,
                soft_max=150.0,
                range_reason="the correlation was made for warm oils",
            ),
            Param(
                "pressure",
                "Pressure of the oil.",
                unit="bar",
                symbol="p",
                required=False,
                default=0.0,
                default_reason="without pressure",
                hard_min=0.0,
                hard_max=3000.0,
                soft_max=1400.0,
                range_reason="stated to hold up to 140 MPa",
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio c_p/c_v of the oil, the isentropic over the isothermal modulus.",
                symbol="κ",
                required=False,
                default=1.12,
                default_reason="typical oil, as in mechanical/F-1202",
                hard_min=1.0,
                soft_max=1.3,
                range_reason="hydraulic oils lie near 1.1 to 1.2",
            ),
            positive("density", "Density at this temperature without pressure.", "kg/m**3", "ρ_0", required=False),
        ),
        outputs=(
            Output("secant_modulus", "Isothermal secant modulus from zero to this pressure.", "MPa", "B"),
            Output("tangent_modulus", "Isothermal tangent modulus at this pressure.", "MPa", "K_T"),
            Output("isentropic_tangent_modulus", "Tangent modulus for fast changes.", "MPa", "K_S"),
            Output("zero_pressure_modulus", "Modulus without pressure.", "MPa", "B_0"),
            Output("pressure_slope", "Rise of the secant modulus with pressure.", "1", "m"),
            Output("volume_reduction", "Share of the volume lost under this pressure.", "1", "ε"),
            Output("density_under_pressure", "Density under this pressure.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "log10(B_0/GPa) = 0.3766·(log10 ν)^0.3307 − 0.2766",
            "m = 5.851 − 0.01382·t",
            "B = B_0 + m·p",
            "K_T = B·(B − p)/B_0, K_S = κ·K_T",
            "ε = p/B, ρ = ρ_0/(1 − ε)",
        ),
        assumptions=(("The oil is a mineral oil without polymer additives and without free air."),),
        limitations=(
            ("Free air makes the oil far softer below about 100 bar: go on with mechanical/F-1204."),
            (
                "The stated error is 3.7 % in one source and 7.3 % in the other. Use a measured value where you "
                "have one, with mechanical/F-1202."
            ),
            ("Water-based and synthetic fluids do not follow this correlation."),
        ),
        sources=(
            SONG_BULK,
            GHOLIZADEH_THESIS,
        ),
        related=(
            "mechanical/F-1202",
            "mechanical/F-1204",
            "mechanical/F-1203",
            "mechanical/F-1103",
        ),
        formula=_formula,
    )
)
