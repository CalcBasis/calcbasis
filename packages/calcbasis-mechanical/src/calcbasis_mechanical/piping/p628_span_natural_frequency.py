"""mechanical/P-628 — first natural frequency of a pipe span in bending."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER, WALL, section
from .p703_span_deflection_slope import SPAN, WEIGHT_PER_LENGTH

CALC_ID = "mechanical/P-628"
G = 9.80665

BEAM_VIBRATION = Source(
    title="Euler-Bernoulli beam: natural frequencies of uniform beams in bending",
    license_status="public_domain",
    note="f_n = λ²/(2π·L²)·√(E·I/m) with λ² = π² (pinned-pinned), 15.4182 (fixed-pinned), 22.3733 (fixed-fixed) "
    "and 3.5160 (cantilever) for the first mode. Standard results found in any vibration text.",
)
SCREENING = Source(
    title="Screening practice for low-frequency piping vibration",
    license_status="method_cited",
    note="Keeping the first mechanical natural frequency of piping spans above a few hertz (4 Hz is a widely "
    "quoted figure) and at least 20 % away from known excitation frequencies is common screening practice. "
    "Written from memory of general practice and not compared with a specific guideline.",
)

# end condition -> λ² of the first bending mode
EIGENVALUES = {
    "simply_supported": math.pi**2,
    "fixed_pinned": 3.926602312**2,
    "fixed_ends": 4.730040745**2,
    "cantilever": 1.875104069**2,
}


def _formula(v, ctx):
    sec = section(v["outside_diameter"], v["wall_thickness"], CALC_ID)
    length = v["span"]
    mass = v["weight_per_length"] / G
    stiffness = v["elastic_modulus"] * 1e9 * sec["inertia"] * 1e-12  # N·m²
    frequency = EIGENVALUES[v["end_condition"]] / (2.0 * math.pi * length**2) * math.sqrt(stiffness / mass)
    out = {
        "natural_frequency": frequency,
        "period": 1.0 / frequency,
        "mass_per_length": mass,
        "bending_stiffness": stiffness / 1e3,
    }
    excitation = v["excitation_frequency"]
    if excitation is not None:
        ratio = excitation / frequency
        out["frequency_ratio"] = ratio
        if 0.8 <= ratio <= 1.2:
            ctx.warn(
                "near_resonance",
                f"The excitation frequency ({excitation:g} Hz) is within 20 % of the natural frequency "
                f"({frequency:.3g} Hz). Change the span or add a support or restraint to move the natural "
                "frequency away.",
            )
    if frequency < 4.0:
        ctx.warn(
            "low_natural_frequency",
            f"The natural frequency is {frequency:.3g} Hz, below the 4 Hz often used as a screening value. "
            "Spans this flexible respond to flow turbulence, slugging and wind; shorten the span or add guides "
            "if the line carries pulsating, two-phase or high-velocity flow.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a pipe span",
        version="1.0.0",
        summary=(
            "First bending natural frequency of a straight pipe span, f = λ²/(2π·L²)·√(E·I/m), for pinned, "
            "fixed, fixed-pinned and cantilever ends, with the mass per length taken from the total weight of "
            "pipe, contents and insulation. Compares it with an excitation frequency if one is given."
        ),
        keywords=(
            "pipe natural frequency",
            "pipe span vibration",
            "beam natural frequency",
            "piping resonance",
            "vibration screening",
            "管道固有频率",
            "管道振动",
            "共振校核",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            WALL,
            WEIGHT_PER_LENGTH,
            ELASTIC_MODULUS,
            SPAN,
            Param(
                "end_condition",
                "How the span is held: 'simply_supported' (resting supports, the conservative choice for a run), "
                "'fixed_pinned', 'fixed_ends' (anchors or clamps that prevent rotation) or 'cantilever' (free end, "
                "such as an unsupported vent or drain stub).",
                kind="choice",
                choices=tuple(EIGENVALUES),
                default="simply_supported",
                default_reason="ordinary pipe supports do not prevent rotation, and this gives the lowest "
                "frequency of the supported cases",
            ),
            Param(
                "excitation_frequency",
                "Frequency of a known excitation to compare with (pump or compressor speed, vane or plunger "
                "passing, pulsation). Optional.",
                unit="Hz",
                symbol="f_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("natural_frequency", "First bending natural frequency.", "Hz", "f_n"),
            Output(
                "frequency_ratio", "Excitation over natural frequency (when an excitation is given).", "1", "f_e/f_n"
            ),
            Output("period", "Period of the first mode.", "s", "T_n", intermediate=True),
            Output("mass_per_length", "Mass per unit length, w/g.", "kg/m", "m", intermediate=True),
            Output("bending_stiffness", "E·I of the pipe.", "kN*m**2", "EI", intermediate=True),
        ),
        formulas=(
            "m = w/g",
            "f_n = λ²/(2π·L²)·√(E·I/m)",
            "λ² = 9.8696 (simply supported), 15.418 (fixed-pinned), 22.373 (fixed ends), 3.5160 (cantilever)",
        ),
        assumptions=(
            "Straight uniform pipe vibrating as a slender elastic beam in one plane; no axial force.",
            "The contents and insulation move with the pipe and add mass but no stiffness.",
            "Supports are rigid in the direction of vibration.",
        ),
        limitations=(
            "Valves, flanges and other concentrated masses lower the frequency and are not included.",
            "Bends, branches and flexible supports lower the frequency of a real system below the straight-span "
            "value; a run with elbows needs a model of the whole system.",
            "Internal pressure, axial load and flow velocity effects are neglected.",
            "This is a screening value, not a vibration assessment: no excitation force, damping or stress is "
            "calculated.",
        ),
        sources=(BEAM_VIBRATION, SCREENING),
        related=("mechanical/P-701", "mechanical/P-703", "mechanical/P-105"),
        formula=_formula,
    )
)
