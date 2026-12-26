"""mechanical/H-4205 — emissivity of a flame with soot and dust."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import fraction, own, positive, scope_error, temperature
from ._radiation import ZERO, emissive_power

CALC_ID = "mechanical/H-4205"


RAYLEIGH = Source(
    title="SAND2010-4800, Test Plan for Validation of the Radiative Transfer Equation",
    publisher="S. Kearney, T. K. Blanchat, A. Ricks, T. Grasser and D. Jernigan, Sandia National Laboratories",
    year=2010,
    license_status="method_cited",
    section="Section 2, equations 4 to 6",
    url="https://www.osti.gov/servlets/purl/992324",
    note=(
        "Read for the absorption coefficient of soot in the limit of small particles and for its mean over "
        "the black body spectrum."
    ),
)
INTEGRAL = own(
    "Emissivity of a layer whose absorption falls with the wavelength",
    "The transmission exp(−κ_λ·L) with κ_λ = C·f_v/λ is integrated over the black body spectrum term by term, which "
    "gives a sum of fourth powers. The sum was compared with a numerical integration.",
)
DUST = own(
    "Shadow of large grains",
    "Grains of the mass c_d and the size d_d have a cross-section of 1.5·c_d/(ρ_d·d_d) per volume; a grain that is not "
    "black takes up the share ε_p of what meets it.",
)
SECOND_RADIATION = 0.014387769  # m·K
ZETA_5 = 1.0369277551433699


def _tail(z: float) -> float:
    """Sum of 1/(1 + z + j)⁴ over all j from 0 on: twelve terms and the remainder after Euler and Maclaurin."""
    total = sum((1.0 + z + j) ** -4 for j in range(12))
    x = 13.0 + z
    return total + 1.0 / (3.0 * x**3) + 0.5 / x**4 + 1.0 / (3.0 * x**5) - 1.0 / (6.0 * x**7)


def _formula(v, ctx):
    kelvin = v["flame_temperature"] + ZERO
    if not 300.0 <= kelvin <= 3500.0:
        raise scope_error(CALC_ID, f"{kelvin:.4g} K lies outside 300 to 3500 K.", "Check the flame temperature.")
    share = v["soot_fraction"]
    if v["soot_concentration"] is not None:
        if share is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: the soot is given twice.", hint="Give one of the two.")
        if v["soot_density"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: soot_density is missing.", hint="It turns mass into volume.")
        share = v["soot_concentration"] / 1000.0 / v["soot_density"]
    dust = [v["dust_concentration"], v["dust_density"], v["dust_size"]]
    if any(x is not None for x in dust) and None in dust:
        raise CalcError("missing_input", f"{CALC_ID}: dust needs concentration, density and size.", hint="Give all.")
    if share is None and dust[0] is None:
        raise CalcError("missing_input", f"{CALC_ID}: neither soot nor dust is given.", hint="Give one of them.")
    share, n, k = share or 0.0, v["refractive_index"], v["absorption_index"]
    constant = 36.0 * math.pi * n * k / ((n**2 - k**2 + 2.0) ** 2 + 4.0 * n**2 * k**2)
    slope = constant * share * kelvin / SECOND_RADIATION
    soot = 1.0 - 90.0 / math.pi**4 * _tail(slope * v["beam_length"]) if share > 0.0 else 0.0
    grains = 0.0
    if dust[0] is not None:
        shadow = 1.5 * dust[0] / 1000.0 / (dust[1] * dust[2] * 1e-6)
        grains = -math.expm1(-v["dust_emissivity"] * shadow * v["beam_length"])
        if dust[2] < 5.0:
            ctx.warn("fine_dust", "Grains below 5 μm are not large against the wavelength: the dust part is a guess.")
    whole = 1.0 - (1.0 - soot) * (1.0 - grains) * (1.0 - v["gas_emissivity"])
    return {
        "emissivity": whole,
        "soot_emissivity": soot,
        "dust_part": grains,
        "mean_absorption": 360.0 * ZETA_5 / math.pi**4 * slope,
        "used_fraction": share,
        "emissive_flux": whole * emissive_power(v["flame_temperature"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Emissivity of a flame or gas with soot and dust",
        version="1.0.0",
        summary=(
            "Emissivity of a flame or of dusty flue gas: soot from its volume fraction and optical constants, "
            "dust from its concentration and grain size, and the gas itself, together with the heat that the "
            "flame radiates."
        ),
        keywords=(
            "soot emissivity",
            "luminous flame emissivity",
            "flame radiation soot volume fraction",
            "dusty gas emissivity",
            "sooty flame radiation",
            "absorption coefficient of soot",
            "碳黑 发射率",
            "含碳黑火焰 黑度",
            "发光火焰 辐射",
            "粉尘 烟气 发射率",
            "火焰黑度",
        ),
        inputs=(
            temperature("flame_temperature", "Temperature of the flame.", "t_f"),
            positive("beam_length", "Mean beam length, for example 3.6·volume/surface.", "m", "L"),
            Param(
                "soot_fraction",
                "Volume of soot per volume of flame; 1e-6 is 1 ppm.",
                unit="1",
                symbol="f_v",
                required=False,
                hard_min=0.0,
                hard_max=1e-3,
            ),
            positive(
                "soot_concentration",
                "Mass of soot per volume of flame, instead of the volume fraction.",
                "g/m**3",
                "c_s",
                required=False,
            ),
            positive(
                "soot_density", "Density of the soot itself, with the concentration.", "kg/m**3", "ρ_s", required=False
            ),
            positive("refractive_index", "Real part n of the refractive index of soot in the infrared.", "1", "n"),
            positive("absorption_index", "Imaginary part k of the refractive index of soot in the infrared.", "1", "k"),
            positive("dust_concentration", "Mass of dust per volume of gas.", "g/m**3", "c_d", required=False),
            positive("dust_density", "Density of the dust grains.", "kg/m**3", "ρ_d", required=False),
            positive("dust_size", "Mean diameter of the grains, volume over surface.", "um", "d_d", required=False),
            fraction(
                "dust_emissivity",
                "Emissivity of the grains.",
                "ε_p",
                required=False,
                default=1.0,
                default_reason="upper limit",
            ),
            fraction(
                "gas_emissivity",
                "Emissivity of the gas without particles, from mechanical/H-4202.",
                "ε_g",
                required=False,
                default=0.0,
                default_reason="particles alone",
            ),
        ),
        outputs=(
            Output("emissivity", "Emissivity of the flame.", "1", "ε"),
            Output("soot_emissivity", "Emissivity of the soot alone.", "1", "ε_s"),
            Output("dust_part", "Emissivity of the dust alone.", "1", "ε_d"),
            Output("mean_absorption", "Mean absorption coefficient of the soot for its own radiation.", "1/m", "κ_P"),
            Output("used_fraction", "Volume fraction of the soot used.", "1", "f_u"),
            Output("emissive_flux", "Heat that the flame radiates per area.", "W/m**2", "q"),
        ),
        formulas=(
            "κ_λ = C·f_v/λ, C = 36·π·n·k/[(n² − k² + 2)² + 4·n²·k²]",
            "ε_s = 1 − (90/π⁴)·Σ 1/(1 + z + j)⁴ over j = 0, 1, 2 …, z = C·f_v·L·T/c_2, c_2 = 0.014387769 m·K",
            "κ_P = (360·ζ(5)/π⁴)·C·f_v·T/c_2, ζ(5) = 1.0369278",
            "ε_d = 1 − exp[−1.5·ε_p·c_d·L/(ρ_d·d_d)]",
            "ε = 1 − (1 − ε_s)·(1 − ε_d)·(1 − ε_g)",
            "q = ε·σ·T⁴, T = t_f + 273.15 K",
            "f_v = c_s/ρ_s when the concentration is given",
        ),
        assumptions=(
            (
                "The soot grains are far smaller than the wavelength, so they absorb and do not scatter; n and k are "
                "the same at all wavelengths."
            ),
            "The dust grains are far larger than the wavelength, so each stops the light that meets its shadow.",
            "Soot, dust and gas absorb independently, and the flame has one temperature.",
        ),
        limitations=(
            (
                "Published optical constants of soot scatter widely, and the emissivity with them: compute with two "
                "sets."
            ),
            (
                "The soot content of a flame has to be measured or taken from a similar burner; no typical values are "
                "given here."
            ),
            "The gas absorbs in bands, so the product rule overstates the sum of a strong gas and strong soot.",
            "Dust between about 1 and 5 μm lies between the two limits and is not covered well.",
        ),
        sources=(
            RAYLEIGH,
            INTEGRAL,
            DUST,
        ),
        related=(
            "mechanical/H-4201",
            "mechanical/H-4202",
            "mechanical/H-4203",
            "mechanical/H-4206",
        ),
        formula=_formula,
    )
)
