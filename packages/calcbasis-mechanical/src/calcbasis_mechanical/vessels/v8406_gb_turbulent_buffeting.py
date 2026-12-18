"""mechanical/V-8406 — turbulent buffeting frequency and amplitude of exchanger tubes (GB/T 151 annex C)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8406"
AMPLITUDE_LIMIT = 0.02  # formula (C-26)
EXCITATION_RATIO = 0.5  # clause C.5.1 c)

GB151_C = Source(
    title="GB/T 151-2026, Heat exchangers, annex C, clauses C.1.3, C.4.3, C.4.4 and C.5.1: formulas (C-2), "
    "(C-25) and (C-26), table C-6, and the worked example of clause C.7",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: the dominant frequency of turbulent buffeting in a bundle from the crossflow "
    "velocity, the tube diameter and the transverse and longitudinal pitches, which the standard computes for "
    "gases only (C-2); the amplitude from the force coefficient, the fluid density, the logarithmic decrement, "
    "the first natural frequency and the tube mass per length (C-25); the force coefficient by position in "
    "the bundle and natural frequency (table C-6, a three-step rule restated in the formulas); the "
    "recommended largest amplitude of 2 % of the tube diameter (C-26) and the criterion that a buffeting "
    "frequency above half the natural frequency together with an amplitude above that limit means likely "
    "vibration and damage (C.5.1). Verification: the standard's worked example (f_t 117.73 and 83.61 Hz, "
    "amplitudes 0.340 and 0.094 mm) is reproduced.",
)


def force_coefficient(frequency: float, zone: str) -> float:
    """C_F of table C-6 for the first natural frequency in Hz."""
    inlet = zone == "inlet"
    if frequency <= 40.0:
        return 0.022 if inlet else 0.012
    if frequency < 88.0:
        return -0.00045 * frequency + 0.04 if inlet else -0.00025 * frequency + 0.022
    return 0.0


def _formula(v, ctx):
    d = v["tube_od"] / 1000.0
    transverse = v["transverse_pitch"] / 1000.0
    row = v["longitudinal_pitch"] / 1000.0
    if transverse <= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the transverse pitch ({v['transverse_pitch']:g} mm) is "
            f"not larger than the tube diameter ({v['tube_od']:g} mm).",
            hint="transverse_pitch is the centre distance of the tubes across the flow.",
        )
    velocity = v["crossflow_velocity"]
    frequency = velocity * d / (row * transverse) * (3.05 * (1.0 - d / transverse) ** 2 + 0.28)
    out = {"turbulence_frequency": frequency}
    natural = v["natural_frequency"]
    response = (v["zone"], v["density"], v["log_decrement"], v["mass_per_length"])
    given = [x is not None for x in response]
    if any(given) and not (all(given) and natural is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the amplitude needs the natural frequency, zone, density, logarithmic decrement and "
            "mass per length together.",
            hint="Leave the last four out to get the frequency check only.",
        )
    excited = False
    if natural is not None:
        ratio = frequency / natural
        out["frequency_ratio"] = ratio
        excited = ratio > EXCITATION_RATIO
    if all(given):
        zone, rho, delta, mass = response
        c_f = force_coefficient(natural, zone)
        amplitude = c_f * rho * d * velocity**2 / (8.0 * math.pi * math.sqrt(delta) * natural**1.5 * mass) * 1000.0
        out["force_coefficient"] = c_f
        out["amplitude"] = amplitude
        out["amplitude_ratio"] = amplitude / v["tube_od"]
        if excited and amplitude > AMPLITUDE_LIMIT * v["tube_od"] * (1.0 + 1e-9):
            ctx.warn(
                "amplitude_above_limit",
                f"The buffeting frequency is above half the natural frequency and the amplitude "
                f"({amplitude:.3f} mm) is more than 2 % of the tube diameter "
                f"({AMPLITUDE_LIMIT * v['tube_od']:.3f} mm): vibration and damage are likely.",
            )
    elif excited:
        ctx.warn(
            "amplitude_to_check",
            f"The buffeting frequency is {out['frequency_ratio']:.2f} of the natural frequency, above 0.5: "
            "check the amplitude against 2 % of the tube diameter.",
        )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Turbulent buffeting frequency and amplitude of exchanger tubes (GB/T 151)",
        version="1.0.0",
        summary=(
            "Dominant turbulent buffeting frequency of a tube bundle in gas crossflow to GB/T 151 annex C, its "
            "ratio to the tube natural frequency, and the tube amplitude against 2 % of the tube diameter."
        ),
        keywords=(
            "turbulent buffeting",
            "buffeting frequency",
            "tube vibration",
            "flow-induced vibration",
            "amplitude",
            "force coefficient",
            "GB/T 151",
            "湍流抖振",
            "抖振主频率",
            "换热管振动",
            "流体诱发振动",
            "振幅",
        ),
        inputs=(
            _positive(
                "crossflow_velocity", "Crossflow velocity on the smallest free area between the tubes.", "m/s", "V"
            ),
            _positive("tube_od", "Tube outside diameter.", "mm", "d_o"),
            _positive("transverse_pitch", "Centre distance of the tubes across the flow.", "mm", "T"),
            _positive(
                "longitudinal_pitch",
                "Centre distance of successive tube rows along the flow (for in-line tubes, of the tubes).",
                "mm",
                "l",
            ),
            _positive(
                "natural_frequency", "First natural frequency of the tube (optional; V-8401).", "Hz", "f_1", False
            ),
            Param(
                "zone",
                "Where the tube is: at the bundle inlet, or away from it (amplitude, optional).",
                kind="choice",
                choices=("inlet", "interior"),
                required=False,
            ),
            _positive("density", "Shell-side fluid density (amplitude, optional).", "kg/m**3", "ρ_o", False),
            _positive("log_decrement", "Logarithmic decrement (amplitude, optional; V-8402).", "1", "δ", False),
            _positive("mass_per_length", "Tube mass per length (amplitude, optional; V-8401).", "kg/m", "m", False),
        ),
        outputs=(
            Output("turbulence_frequency", "Dominant turbulent buffeting frequency.", "Hz", "f_t"),
            Output("frequency_ratio", "Buffeting over natural frequency.", "1", "f_t/f_1"),
            Output("amplitude", "Tube amplitude under turbulent buffeting.", "mm", "y_t"),
            Output("amplitude_ratio", "Amplitude over tube diameter.", "1", "y_t/d_o"),
            Output("force_coefficient", "Force coefficient C_F.", "1", "C_F", intermediate=True),
        ),
        formulas=(
            "f_t = V·d_o/(l·T)·[3.05·(1 − d_o/T)² + 0.28]",
            "y_t = C_F·ρ_o·d_o·V²/(8·π·δ^0.5·f_1^1.5·m)",
            "C_F = 0.022 (f_1 ≤ 40 Hz), 0.04 − 0.00045·f_1 (40 to 88 Hz), 0 (f_1 ≥ 88 Hz) at the inlet",
            "C_F = 0.012 (f_1 ≤ 40 Hz), 0.022 − 0.00025·f_1 (40 to 88 Hz), 0 (f_1 ≥ 88 Hz) away from the inlet",
            "y_t ≤ 0.02·d_o",
        ),
        assumptions=(
            "Single-phase shell-side fluid; the standard computes the buffeting frequency for gases only.",
            "For a triangular layout at 30° the transverse pitch is the tube pitch and the row pitch is 0.866 of it.",
        ),
        limitations=(
            "Units are fixed by the empirical force coefficient: hertz, metres, kilograms.",
            "Fluidelastic instability (V-8404) and vortex shedding (V-8405) are checked separately.",
        ),
        sources=(GB151_C,),
        related=(
            "mechanical/V-8401",
            "mechanical/V-8402",
            "mechanical/V-8404",
            "mechanical/V-8405",
            "mechanical/V-8407",
        ),
        formula=_formula,
    )
)
