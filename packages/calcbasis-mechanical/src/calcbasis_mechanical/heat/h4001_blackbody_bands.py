"""mechanical/H-4001 — emissive power of a black body and its share in a band."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import _ahtt, positive, scope_error, temperature
from ._radiation import SIGMA, ZERO, emissivity

CALC_ID = "mechanical/H-4001"


C2 = 14387.768775039337  # h·c/k in µm·K, exact in the SI of 2019
PEAK = 4.965114231744276
AHTT_BANDS = _ahtt(
    "Problem 10.52, equations 10.60 and 10.61, table 10.7",
    "Read for the radiation fraction; table 10.7 is used as verification. The constants h, c and k are exact in the "
    "SI of 2019.",
)


def share_below(product: float) -> float:
    """Share of the power of a black body below λ·T in µm·K."""
    if product <= 0.0:
        return 0.0
    x = C2 / product
    if x > 700.0:
        return 0.0
    if x < 0.5:  # Planck's integrand as a power series
        tail = x**3 * (1 / 3 - x / 8 + x**2 / 60 - x**4 / 5040 + x**6 / 272160 - x**8 / 13305600)
        return 1.0 - 15.0 / math.pi**4 * tail
    total, n = 0.0, 0
    while n == 0 or n * x < 45.0:
        n += 1
        total += math.exp(-n * x) * (x**3 / n + 3.0 * x**2 / n**2 + 6.0 * x / n**3 + 6.0 / n**4)
    return 15.0 / math.pi**4 * total


def _formula(v, ctx):
    t = v["temperature"] + ZERO
    if t <= 0.0:
        raise scope_error(CALC_ID, "a body at absolute zero emits nothing.", "Check the temperature.")
    if v["wavelength_2"] is not None and v["wavelength_2"] <= v["wavelength_1"]:
        raise scope_error(CALC_ID, "the band has no width.", "wavelength_2 must be greater than wavelength_1.")
    power = SIGMA * t**4
    below = share_below(v["wavelength_1"] * t)
    above = share_below(v["wavelength_2"] * t) if v["wavelength_2"] is not None else 1.0
    low, high = 1000.0, 10000.0
    for _ in range(60):
        middle = (low + high) / 2.0
        if share_below(middle) < 0.5:
            low = middle
        else:
            high = middle
    return {
        "black_power": power,
        "peak_wavelength": C2 / (PEAK * t),
        "share_below_1": below,
        "share_below_2": above,
        "band_share": above - below,
        "band_power": v["emissivity"] * (above - below) * power,
        "peak_spectral_power": 15.0 / math.pi**4 * power * PEAK**5 * t / (C2 * math.expm1(PEAK)),
        "median_wavelength": (low + high) / 2.0 / t,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Black body radiation: power, peak wavelength and share of a wavelength band",
        version="1.0.0",
        summary=(
            "Power that a black or grey surface emits at a temperature, the wavelength of its peak, and the share "
            "and power between two wavelengths: windows and filters, infrared cameras and heaters, sunlight "
            "through glass."
        ),
        keywords=(
            "blackbody emissive power",
            "Planck band emission fraction",
            "Wien displacement peak wavelength",
            "radiation fractional function",
            "infrared wavelength band power",
            "黑体辐射力",
            "维恩位移定律 峰值波长",
            "波段辐射份额",
            "普朗克定律",
            "红外波段",
        ),
        inputs=(
            temperature("temperature", "Temperature of the surface.", "t"),
            emissivity(
                "emissivity", "Emissivity in the band.", "ε", required=False, default=1.0, default_reason="black body"
            ),
            Param(
                "wavelength_1",
                "Lower end of the band; 0 when left out.",
                unit="um",
                symbol="λ_1",
                required=False,
                default=0.0,
                default_reason="from the shortest wavelength",
                hard_min=0.0,
            ),
            positive(
                "wavelength_2",
                "Upper end of the band; without it the band has no upper end.",
                "um",
                "λ_2",
                required=False,
            ),
        ),
        outputs=(
            Output("black_power", "Emissive power of a black body over all wavelengths.", "W/m**2", "E_b"),
            Output("peak_wavelength", "Wavelength of the greatest spectral power.", "um", "λ_m"),
            Output("share_below_1", "Share of a black body below the lower end.", "1", "F_1"),
            Output("share_below_2", "Share of a black body below the upper end.", "1", "F_2"),
            Output("band_share", "Share of a black body in the band.", "1", "F_b"),
            Output("band_power", "Power that the surface emits in the band.", "W/m**2", "E_s"),
            Output("peak_spectral_power", "Spectral power of a black body at the peak.", "W/(m**2*um)", "e_m"),
            Output("median_wavelength", "Wavelength below which half of the power lies.", "um", "λ_h"),
        ),
        formulas=(
            "E_b = σ·T⁴",
            "x = c_2/(λ·T), F(λ·T) = (15/π⁴)·Σ exp(−n·x)·(x³/n + 3·x²/n² + 6·x/n³ + 6/n⁴), n = 1, 2, …",
            "F_b = F(λ_2·T) − F(λ_1·T), E_s = ε·F_b·E_b",
            "λ_m = c_2/(x_m·T), x_m = 4.965114 the root of x = 5·(1 − exp(−x))",
            "e_m = (15/π⁴)·E_b·x_m⁵·T/(c_2·(exp(x_m) − 1))",
            "λ_h: F(λ_h·T) = 1/2",
        ),
        assumptions=(
            "The body is much larger than the wavelengths and emits into vacuum or air.",
            "The emissivity is the same over the whole band.",
        ),
        limitations=("Real surfaces change their emissivity with the wavelength: work through the bands one by one.",),
        sources=(AHTT_BANDS,),
        related=(
            "mechanical/H-4008",
            "mechanical/V-9017",
        ),
        formula=_formula,
    )
)
