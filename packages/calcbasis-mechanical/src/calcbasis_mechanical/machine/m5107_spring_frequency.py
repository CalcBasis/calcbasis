"""mechanical/M-5107 — natural frequency (surge) of a helical compression spring."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._spring import IS_7906_1, SHEAR_MODULUS, active, coil, index, wire

CALC_ID = "mechanical/M-5107"

SURGE = Source(
    title="Compression waves in a helical spring",
    license_status="own_derivation",
    note="The active coils have the rate R and the mass m_f = ρ·π²·d²·D·n/4, so a wave needs the time √(m_f/R) from end to "
    "end. Both ends held: f = √(R/m_f)/2, which gives d/(2·π·n·D²)·√(G/(2·ρ)); one end free: half of that. In the "
    "units of IS 7906-1 the factor is 3558.8, printed there as 3560.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    index(CALC_ID, ctx, d, big_d)
    # N/mm² over kg/m³: 1 MPa = 1e6 kg/(m·s²); d/D² in 1/mm = 1e3 1/m
    speed = math.sqrt(v["shear_modulus"] * 1e6 / (2.0 * v["density"]))
    held = d / (2.0 * math.pi * n * big_d**2) * 1000.0 * speed
    first = held if v["ends"] == "both_held" else held / 2.0
    result = {
        "natural_frequency": first,
        "second_frequency": first * (2.0 if v["ends"] == "both_held" else 3.0),
        "spring_mass": v["density"] * math.pi**2 * d**2 * big_d * n / 4.0 * 1e-9,
    }
    drive = v["excitation_frequency"]
    if drive is not None:
        ratio = first / drive
        order = max(round(ratio), 1)
        result["frequency_ratio"] = ratio
        if ratio < 1.0 or (order <= 10 and abs(ratio - order) < 0.1):
            ctx.warn(
                "resonance",
                f"The natural frequency is {ratio:.3g} times the excitation. Below 1, or close to a small whole number, the "
                "coils can swing up and the stress rises. Use a stiffer or lighter spring.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring natural frequency",
        version="1.0.0",
        summary=(
            "Natural frequency of the coils of a compression spring, its next higher one, and the distance to the frequency that "
            "drives the spring."
        ),
        keywords=(
            "spring surge",
            "spring natural frequency",
            "spring resonance",
            "valve spring",
            "弹簧固有频率",
            "弹簧共振",
            "弹簧颤振",
            "气门弹簧",
        ),
        inputs=(
            wire(),
            coil(),
            active(),
            Param(
                "ends",
                "both_held: both ends rest on parts. one_free: one end swings freely.",
                kind="choice",
                choices=("both_held", "one_free"),
                default="both_held",
                default_reason="spring between two seats",
            ),
            positive("excitation_frequency", "Working frequency of the spring.", "Hz", "f_a", required=False),
            SHEAR_MODULUS,
            positive(
                "density",
                "Density of the wire.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="spring steel",
            ),
        ),
        outputs=(
            Output("natural_frequency", "Lowest natural frequency of the coils.", "Hz", "f_e"),
            Output("second_frequency", "Next higher natural frequency.", "Hz", "f_2"),
            Output("frequency_ratio", "Natural frequency over working frequency.", "1", "r"),
            Output("spring_mass", "Mass of the active coils.", "kg", "m_f"),
        ),
        formulas=(
            "both ends held: f_e = d/(2·π·n·D²)·√(G/(2·ρ)), f_2 = 2·f_e",
            "one end free: f_e = d/(4·π·n·D²)·√(G/(2·ρ)), f_2 = 3·f_e",
            "m_f = ρ·π²·d²·D·n/4, r = f_e/f_a",
        ),
        assumptions=("Round wire and constant pitch, no damping, coils that do not touch.",),
        limitations=(
            "Cams excite higher harmonics too; the ratio should stay away from small whole numbers. The warning within 0.1 of a "
            "whole number up to 10 is a choice of this calculation.",
            "The frequency of a mass that stands on the spring is a different one, with the rate from mechanical/M-5101.",
        ),
        sources=(IS_7906_1, SURGE),
        related=("mechanical/M-5101", "mechanical/M-5109"),
        formula=_formula,
    )
)
