"""mechanical/V-8407 — acoustic natural frequencies of a tube bundle in gas and the resonance check."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8407"

ACOUSTIC = Source(
    title="Acoustic resonance of gas in tube bundles: standing waves across the shell (R. D. Blevins, "
    "Flow-Induced Vibration; TEMA Standards, section 6, V-12.3)",
    license_status="method_cited",
    note="Standing waves across the flow and the tube axis have the frequencies f_n = n·c_e/(2·w), with w the "
    "width of the chamber (the shell diameter). The tubes slow the waves: Parker's correction, as given by "
    "Blevins, is c_e = c/√(1 + σ) with σ the fraction of the volume taken by tubes, 0.9069·(d/p)² for "
    "triangular and 0.7854·(d/p)² for square pitch (geometry). The speed of sound in a gas is √(γ·p/ρ). "
    "Resonance is to be expected when a vortex shedding or turbulent buffeting frequency lies within about "
    "20 % of an acoustic frequency. Checked against GB/T 151-2026 annex C, which was read: formula (C-3) is "
    "this effective sound speed with the coefficients 0.907 and 0.785 (it also has the compressibility factor "
    "under the root, which is taken as 1 here), formula (C-4) is the frequency, and formula (C-27) takes "
    "resonance as possible when the acoustic frequency lies between 0.8 and 1.2 times the excitation "
    "frequency, where this calculation tests the excitation frequency against 0.8 to 1.2 times the acoustic "
    "frequency; the two bands differ by a few percent at their edges. The standard's further resonance "
    "parameters, formulas (C-28) to (C-30), are in the hosted V-8408. Its worked example (c 271.46 m/s, f_a "
    "135.73 Hz) is a verification case. Neither Blevins nor TEMA was read.",
)

SOLIDITY = {"triangular": math.pi / (2.0 * math.sqrt(3.0)), "square": math.pi / 4.0}
MODES = (1, 2, 3)
BAND = 0.2


def effective_speed(speed: float, solidity: float) -> float:
    return speed / math.sqrt(1.0 + solidity)


def _formula(v, ctx):
    ratio = v["tube_od"] / v["tube_pitch"]
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the tube pitch ({v['tube_pitch']:g} mm) is not larger "
            f"than the tube diameter ({v['tube_od']:g} mm).",
            hint="tube_pitch is the centre distance between tubes.",
        )
    speed = v["speed_of_sound"]
    gas = (v["specific_heat_ratio"], v["pressure"], v["density"])
    if speed is None:
        if any(x is None for x in gas):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give the speed of sound, or the specific heat ratio, pressure and density of the gas.",
                hint="c = √(γ·p/ρ) is used when speed_of_sound is not given.",
            )
        speed = math.sqrt(gas[0] * gas[1] * 1000.0 / gas[2])
    solidity = SOLIDITY[v["layout"]] * ratio * ratio
    c_eff = effective_speed(speed, solidity)
    width = v["shell_diameter"] / 1000.0
    out = {"effective_speed_of_sound": c_eff, "speed_of_sound_used": speed, "solidity": solidity}
    freqs = {n: n * c_eff / (2.0 * width) for n in MODES}
    for n in MODES:
        out[f"acoustic_frequency_{n}"] = freqs[n]
    excite = v["excitation_frequency"]
    if excite is not None:
        nearest = min(MODES, key=lambda n: abs(excite / freqs[n] - 1.0))
        out["frequency_ratio"] = excite / freqs[nearest]
        out["nearest_mode"] = float(nearest)
        if abs(excite / freqs[nearest] - 1.0) <= BAND + 1.0e-9:
            ctx.warn(
                "acoustic_resonance_possible",
                f"The excitation frequency ({excite:.1f} Hz) is within 20 % of acoustic mode {nearest} "
                f"({freqs[nearest]:.1f} Hz): resonance is possible. De-tuning baffles along the flow raise the "
                "acoustic frequencies.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acoustic resonance frequencies of a tube bundle in gas",
        version="1.0.0",
        summary=(
            "First three acoustic natural frequencies of the gas across the shell of a tubular exchanger, "
            "with the speed of sound reduced for the tubes, and a check whether a vortex shedding or buffeting "
            "frequency falls within 20 % of one of them."
        ),
        keywords=(
            "acoustic resonance",
            "acoustic natural frequency",
            "standing wave",
            "flow-induced vibration",
            "speed of sound",
            "de-tuning baffle",
            "声共振",
            "声学固有频率",
            "驻波",
            "流致振动",
            "声速",
        ),
        inputs=(
            Param(
                "shell_diameter",
                "Width of the gas space across the flow and the tube axis (the shell inside diameter, or the "
                "width between de-tuning baffles).",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("tube_od", "Tube outside diameter.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("tube_pitch", "Tube centre distance.", unit="mm", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "layout",
                "Tube layout (rotated layouts have the same solidity).",
                kind="choice",
                choices=tuple(SOLIDITY),
            ),
            Param(
                "speed_of_sound",
                "Speed of sound in the shell-side gas (optional, instead of the three gas properties).",
                unit="m/s",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat_ratio",
                "Ratio of specific heats of the gas (optional).",
                unit="1",
                symbol="γ",
                required=False,
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "pressure",
                "Absolute shell-side pressure (optional).",
                unit="kPa",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Gas density at that pressure (optional).",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "excitation_frequency",
                "Vortex shedding or turbulent buffeting frequency to compare (optional).",
                unit="Hz",
                symbol="f_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("acoustic_frequency_1", "First acoustic frequency across the shell.", "Hz", "f_a1"),
            Output("acoustic_frequency_2", "Second acoustic frequency.", "Hz", "f_a2"),
            Output("acoustic_frequency_3", "Third acoustic frequency.", "Hz", "f_a3"),
            Output("frequency_ratio", "Excitation frequency over the nearest acoustic frequency.", "1", "f_e/f_a"),
            Output("effective_speed_of_sound", "Speed of sound reduced for the tubes.", "m/s", "c_e"),
            Output("nearest_mode", "Acoustic mode nearest the excitation frequency.", "1", "n", intermediate=True),
            Output("speed_of_sound_used", "Speed of sound in the gas alone.", "m/s", "c_0", intermediate=True),
            Output("solidity", "Fraction of the volume taken by tubes.", "1", "σ", intermediate=True),
        ),
        formulas=(
            "c = √(γ·P/ρ)",
            "σ = 0.9069·(d/p)² (triangular), 0.7854·(d/p)² (square); c_e = c/√(1 + σ)",
            "f_an = n·c_e/(2·w), n = 1, 2, 3",
            "resonance possible when 0.8 ≤ f_e/f_an ≤ 1.2",
        ),
        assumptions=("Gas on the shell side; standing waves across the full width given.",),
        limitations=(
            "Liquids do not show this resonance in practice.",
            "The check is on frequency only; whether the sound is actually excited also depends on the flow "
            "velocity and the bundle geometry.",
        ),
        sources=(ACOUSTIC,),
        related=("mechanical/V-8401", "mechanical/V-6306", "mechanical/V-9203"),
        formula=_formula,
    )
)
