"""mechanical/V-8405 — vortex shedding frequency of exchanger tubes and the resonant amplitude."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8405"

SHEDDING = Source(
    title="Vortex shedding from tubes in crossflow and the resonant response of a tube span (vibration theory; "
    "TEMA Standards, section 6, V-11.2 and V-12.1; Blevins, Flow-Induced Vibration)",
    license_status="public_domain_theory",
    note="Vortices leave a tube at the frequency f_vs = S·V/d, S being the Strouhal number (about 0.2 for a "
    "single cylinder, 0.1 to 0.8 in arrays depending on layout and pitch; chart values, an input here). The "
    "amplitude is the first-mode resonant response of a pinned span to the lift force ½·C_L·ρ·V²·d per length: "
    "modal force 2·F·L/π, modal mass m·L/2 and the resonant magnification π/δ give "
    "y = C_L·ρ·d·V²/(2·π²·δ·f_n²·m), derived here from beam vibration theory. Checked against GB/T 151-2026 "
    "annex C, which was read: formula (C-1) is this frequency and formula (C-24) this amplitude; the "
    "acceptance values quoted in the notes are those of its clause C.5.1 (a shedding frequency above half the "
    "natural frequency calls for the amplitude check) and formula (C-26) (amplitude at most 2 % of the tube "
    "diameter). Its figure C-1 gives the Strouhal number and its table C-5 the lift coefficient by layout and "
    "pitch ratio; both are inputs here. Its worked example (f_V 74.48 Hz, y_V 1.568 mm) is a verification "
    "case. TEMA was not read.",
)

BAND = 0.2
AMPLITUDE_LIMIT = 0.02


def _formula(v, ctx):
    d = v["tube_od"] / 1000.0
    velocity = v["crossflow_velocity"]
    shedding = v["strouhal_number"] * velocity / d
    out = {"vortex_frequency": shedding}
    natural = v["natural_frequency"]
    response = (v["lift_coefficient"], v["density"], v["log_decrement"], v["mass_per_length"])
    given = [x is not None for x in response]
    if any(given) and not (all(given) and natural is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the amplitude needs the natural frequency, lift coefficient, density, logarithmic "
            "decrement and mass per length together.",
            hint="Leave all four out to get the frequency check only.",
        )
    if natural is not None:
        ratio = shedding / natural
        out["frequency_ratio"] = ratio
        if abs(ratio - 1.0) <= BAND + 1.0e-9:
            ctx.warn(
                "vortex_resonance",
                f"The shedding frequency ({shedding:.1f} Hz) is within 20 % of the natural frequency "
                f"({natural:.1f} Hz): the tube locks in and vibrates at resonance.",
            )
        elif ratio > 0.5:
            ctx.warn(
                "frequency_margin_small",
                f"The shedding frequency is {ratio:.2f} of the natural frequency; a ratio below 0.5 is the usual "
                "target.",
            )
    if all(given):
        c_l, rho, delta, mass = response
        amplitude = c_l * rho * d * velocity**2 / (2.0 * math.pi**2 * delta * natural**2 * mass) * 1000.0
        out["resonant_amplitude"] = amplitude
        out["amplitude_ratio"] = amplitude / v["tube_od"]
        if amplitude > AMPLITUDE_LIMIT * v["tube_od"]:
            ctx.warn(
                "amplitude_above_limit",
                f"The resonant amplitude ({amplitude:.2f} mm) is more than 2 % of the tube diameter "
                f"({AMPLITUDE_LIMIT * v['tube_od']:.2f} mm).",
            )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Vortex shedding frequency and amplitude of exchanger tubes",
        version="1.0.0",
        summary=(
            "Vortex shedding frequency of tubes in crossflow from the Strouhal number, its ratio to the tube "
            "natural frequency, and the amplitude the span would reach if it locked in at resonance."
        ),
        keywords=(
            "vortex shedding",
            "Strouhal number",
            "tube vibration",
            "lock-in",
            "resonant amplitude",
            "flow-induced vibration",
            "旋涡脱落",
            "卡门涡街",
            "斯特劳哈尔数",
            "换热管振动",
            "振幅",
        ),
        inputs=(
            _positive("crossflow_velocity", "Reference crossflow (gap) velocity.", "m/s", "V"),
            _positive("tube_od", "Tube outside diameter.", "mm", "d"),
            Param(
                "strouhal_number",
                "Strouhal number for the layout and pitch (about 0.2 for a single tube). No default.",
                unit="1",
                symbol="S",
                hard_min=0.05,
                hard_max=1.5,
            ),
            _positive("natural_frequency", "Natural frequency of the span (optional; V-8401).", "Hz", "f_n", False),
            _positive("lift_coefficient", "Fluctuating lift coefficient (optional). No default.", "1", "C_L", False),
            _positive("density", "Shell-side fluid density (optional).", "kg/m**3", "ρ", False),
            _positive("log_decrement", "Logarithmic decrement of damping (optional).", "1", "δ", False),
            _positive("mass_per_length", "Effective tube mass per length (optional).", "kg/m", "m", False),
        ),
        outputs=(
            Output("vortex_frequency", "Vortex shedding frequency.", "Hz", "f_vs"),
            Output("frequency_ratio", "Shedding over natural frequency.", "1", "f_vs/f_n"),
            Output("resonant_amplitude", "Mid-span amplitude at resonance.", "mm", "y"),
            Output("amplitude_ratio", "Amplitude over tube diameter.", "1", "y/d"),
        ),
        formulas=(
            "f_vs = S·V/d",
            "y = C_L·ρ·d·V²/(2·π²·δ·f_n²·m)",
        ),
        assumptions=(
            "Amplitude: pinned span in its first mode, lift force uniform and in phase over the span, at resonance.",
        ),
        limitations=(
            "The amplitude is an upper estimate for the resonant condition; away from resonance it is far smaller.",
            "In liquids and in the first rows; deep inside gas-filled bundles shedding is weak and acoustic "
            "resonance (V-8407) is the concern.",
        ),
        sources=(SHEDDING,),
        related=("mechanical/V-8401", "mechanical/V-8404", "mechanical/V-8407", "mechanical/V-6306"),
        formula=_formula,
    )
)
