"""mechanical/P-920 — sound pressure level from a relief vent or flare tip (API 521 form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-920"

API_521_NOISE = Source(
    title="API Standard 521, Pressure-relieving and Depressuring Systems, noise from atmospheric discharge",
    license_status="method_cited",
    note="L_30 = L + 10·log10(0.5·ṁ·c²) at 30 m from the tip and L_p = L_30 − 20·log10(r/30 m) at other "
    "distances, with L read from the standard's curve against the pressure ratio across the device. The "
    "curve is taken from the two-line fit in the open-source fluids library (MIT licence), "
    "L = 87.9084·lg(PR) + 12.7647 below the intersection at PR ≈ 2.94 and 4.8239·lg(PR) + 51.6217 above, "
    "and the result reproduces the standard's worked example as that library quotes it (113.68 dB). The "
    "standard itself was not consulted.",
    url="https://fluids.readthedocs.io/fluids.safety_valve.html",
)


def curve_level(pressure_ratio: float) -> float:
    lg = math.log10(pressure_ratio)
    return min(87.9084 * lg + 12.7647, 4.8239 * lg + 51.6217)


def _formula(v, ctx):
    p1, p2 = v["upstream_pressure"], v["atmospheric_pressure"]
    if p1 <= p2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the upstream pressure ({p1:g} kPa) must be above the atmospheric pressure ({p2:g} kPa).",
            hint="Both are absolute pressures.",
        )
    ratio = p1 / p2
    level = curve_level(ratio)
    power_term = 10.0 * math.log10(0.5 * v["mass_flow"] * v["speed_of_sound"] ** 2)
    at_30 = level + power_term
    distance = v["distance"]
    at_r = at_30 - 20.0 * math.log10(distance / 30.0)
    if ratio > 10.0:
        ctx.warn(
            "pressure_ratio_beyond_curve",
            f"The pressure ratio {ratio:.3g} is beyond the range of the standard's figure, about 1.5 to 10; "
            "the level is extrapolated.",
        )
    if distance < 10.0:
        ctx.warn(
            "close_to_source",
            f"At {distance:g} m the receiver is close to the source. Spherical spreading from a point is a "
            "poor model there and the level is only indicative.",
        )
    return {
        "sound_pressure_level": at_r,
        "level_at_30_m": at_30,
        "curve_level": level,
        "pressure_ratio": ratio,
        "acoustic_power_term": power_term,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Noise from a relief vent or flare tip",
        version="1.0.0",
        summary=(
            "Sound pressure level at a distance from an atmospheric relief vent or flare tip by the method "
            "of API 521: a level read from the standard's curve for the pressure ratio, plus a term for "
            "the kinetic power of the jet, corrected for distance by spherical spreading."
        ),
        keywords=(
            "relief valve noise",
            "vent noise API 521",
            "flare noise level",
            "sound pressure level atmospheric discharge",
            "blowdown noise",
            "排放噪声",
            "安全阀噪声",
            "放空噪声",
            "火炬噪声",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Mass flow discharged.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upstream_pressure",
                "Absolute pressure upstream of the relief device or restriction.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Absolute pressure at the outlet.",
                unit="kPa",
                symbol="p_2",
                default=101.325,
                default_reason="Standard atmosphere at sea level.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed_of_sound",
                "Speed of sound in the gas at the relief device (mechanical/P-404).",
                unit="m/s",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=150.0,
                soft_max=1400.0,
                range_reason="Gases lie between about 150 m/s (heavy vapours) and 1300 m/s (hydrogen).",
            ),
            Param(
                "distance",
                "Distance from the vent or flare tip to the receiver.",
                unit="m",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("sound_pressure_level", "Sound pressure level at the receiver.", "dB", "L_p"),
            Output("level_at_30_m", "Sound pressure level 30 m from the tip.", "dB", "L_30"),
            Output("curve_level", "Level from the curve for the pressure ratio.", "dB", "L", intermediate=True),
            Output("pressure_ratio", "p_1/p_2.", "1", "PR", intermediate=True),
            Output("acoustic_power_term", "10·log10(0.5·ṁ·c²).", "dB", intermediate=True),
        ),
        formulas=(
            "PR = p_1/p_2",
            "L = min(87.9084·lg PR + 12.7647, 4.8239·lg PR + 51.6217)",
            "L_30 = L + 10·lg(0.5·ṁ·c²), ṁ in kg/s and c in m/s",
            "L_p = L_30 − 20·lg(r/30 m)",
        ),
        assumptions=(
            "A single point source radiating equally in all directions, with no reflection, shielding or "
            "atmospheric absorption.",
            "The level is an overall, unweighted sound pressure level.",
        ),
        limitations=(
            "The curve is a fit to the figure of the standard, which covers pressure ratios of about 1.5 to "
            "10 (range quoted from memory); outside it the result is extrapolated.",
            "Combustion noise of a flare is not included: at a flare tip it adds to the jet noise.",
            "Silencers, low-noise tips and the noise radiated through the wall of the outlet pipe are not covered.",
        ),
        sources=(API_521_NOISE,),
        related=("mechanical/P-404", "mechanical/P-901", "mechanical/P-915", "mechanical/P-919"),
        formula=_formula,
    )
)
