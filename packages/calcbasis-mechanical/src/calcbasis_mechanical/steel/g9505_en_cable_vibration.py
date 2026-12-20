"""mechanical/G-9505 — screening of stay cable vibration risk to EN 1993-1-11 section 8.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9505"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_11 = Source(
    title="EN 1993-1-11:2006 Eurocode 3 — Design of structures with tension components",
    publisher="CEN",
    license_status="method_cited",
    section="8.3 (2), (3), (5), (6)",
    note="Stays shorter than 70 m to 80 m generally impose no risk and need no dampers; stays longer than 80 m "
    "need provision for dampers giving a critical damping ratio above 0.5 %. The cable's excitation "
    "frequency should not be within 20 % of the structure's frequency ω or 2ω. At a wind speed of 15 m/s "
    "the amplitude should not exceed L/500.",
)
STRING = Source(
    title="Natural frequency of a taut string",
    license_status="own_derivation",
    note="f_n = n/(2·L)·√(T/m), neglecting sag and bending stiffness; used only when the cable frequency is "
    "not given directly. The 20 % band is read as |f/f_s − 1| ≤ 0.2 and |f/(2·f_s) − 1| ≤ 0.2.",
)


def string_frequency(length: float, tension_kn: float, mass: float, mode: int = 1) -> float:
    """Natural frequency in Hz of a taut string: L in m, T in kN, m in kg/m."""
    return mode / (2.0 * length) * math.sqrt(tension_kn * 1000.0 / mass)


def _formula(v, ctx):
    length = v["cable_length"]
    freq = v.get("cable_frequency")
    if freq is None:
        if v.get("tension") is None or v.get("mass_per_length") is None:
            raise CalcError(
                "missing_input",
                "Give cable_frequency, or tension and mass_per_length to estimate it.",
                hint="The taut-string estimate needs the cable force and its mass per metre including sheathing.",
            )
        freq = string_frequency(length, v["tension"], v["mass_per_length"], int(v["mode_number"]))
    if length < 70.0:
        length_class = 1
    elif length <= 80.0:
        length_class = 2
        ctx.warn(
            "transition_length",
            "Between 70 m and 80 m EN 1993-1-11 gives no firm rule; consider making provision for dampers.",
        )
    else:
        length_class = 3
    required_damping = 0.5 if length_class == 3 else None
    damping = v.get("damping_ratio")
    if length_class == 3:
        if damping is None:
            ctx.warn(
                "dampers_needed",
                "The stay is longer than 80 m: make provision for dampers giving a damping ratio above 0.5 %.",
            )
        elif damping <= 0.5:
            ctx.warn("damping_too_low", f"The damping ratio {damping:.2f} % does not exceed 0.5 %.")
    ratio1 = ratio2 = None
    fs = v.get("structure_frequency")
    if fs is not None:
        ratio1 = freq / fs
        ratio2 = freq / (2.0 * fs)
        if abs(ratio1 - 1.0) <= 0.2 or abs(ratio2 - 1.0) <= 0.2:
            ctx.warn(
                "frequency_overlap",
                f"The cable frequency {freq:.3g} Hz is within 20 % of the structure's frequency or twice it: "
                "risk of parametric resonance.",
            )
    amplitude_limit = length * 1000.0 / 500.0
    amplitude_ratio = None
    if v.get("amplitude") is not None:
        amplitude_ratio = v["amplitude"] / amplitude_limit
        if amplitude_ratio > 1.0:
            ctx.warn("amplitude_exceeded", f"The amplitude exceeds L/500 = {amplitude_limit:.0f} mm.")
    return {
        "length_class": length_class,
        "required_damping": required_damping,
        "cable_frequency": freq,
        "frequency_ratio": ratio1,
        "double_frequency_ratio": ratio2,
        "amplitude_limit": amplitude_limit,
        "amplitude_ratio": amplitude_ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stay cable vibration screening (EN 1993-1-11)",
        version="1.0.0",
        summary=(
            "Screens a stay cable for wind, rain and parametric vibration with the rules of EN 1993-1-11 8.3: "
            "the length above which dampers are needed, the 0.5 % damping target, the 20 % frequency band "
            "around the structure's frequency and twice it, and the L/500 amplitude limit at 15 m/s wind. "
            "The cable frequency can be entered or estimated as a taut string."
        ),
        keywords=(
            "stay cable vibration",
            "rain wind vibration",
            "parametric resonance",
            "cable damper",
            "cable natural frequency",
            "EN 1993-1-11",
            "斜拉索风雨振",
            "拉索涡振",
            "拉索参数激励",
            "拉索阻尼器",
        ),
        inputs=(
            Param("cable_length", "Length of the stay cable.", unit="m", symbol="L", **_POS),
            Param(
                "cable_frequency",
                "Natural frequency of the cable mode considered.",
                unit="Hz",
                symbol="f",
                required=False,
                **_POS,
            ),
            Param(
                "tension", "Cable force, for the taut-string estimate.", unit="kN", symbol="T", required=False, **_POS
            ),
            Param(
                "mass_per_length",
                "Mass per metre including sheathing, for the taut-string estimate.",
                unit="kg/m",
                symbol="m",
                required=False,
                **_POS,
            ),
            Param(
                "mode_number",
                "Mode number for the taut-string estimate.",
                unit="1",
                symbol="n",
                required=False,
                default=1,
                default_reason="The first mode is the one most often excited.",
                hard_min=1,
                whole=True,
            ),
            Param(
                "structure_frequency",
                "Natural frequency of the deck or pylon mode that can excite the cable.",
                unit="Hz",
                symbol="f_s",
                required=False,
                **_POS,
            ),
            Param(
                "damping_ratio",
                "Critical damping ratio provided.",
                unit="percent",
                symbol="ζ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "amplitude",
                "Predicted or measured amplitude at a wind speed of 15 m/s.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("length_class", "1: shorter than 70 m; 2: 70 m to 80 m; 3: longer than 80 m.", "1", "class"),
            Output("required_damping", "Damping ratio to exceed.", "percent", "ζ_min"),
            Output("cable_frequency", "Cable frequency used.", "Hz", "f"),
            Output("frequency_ratio", "Cable frequency over structure frequency.", "1", "f/f_s"),
            Output("double_frequency_ratio", "Cable frequency over twice the structure frequency.", "1", "f/(2·f_s)"),
            Output("amplitude_limit", "Amplitude limit L/500.", "mm", "a_lim"),
            Output("amplitude_ratio", "Amplitude over the limit.", "1", "a/a_lim"),
        ),
        formulas=(
            "f_n = n/(2·L)·√(T/m)",
            "|f/f_s − 1| > 0.2 and |f/(2·f_s) − 1| > 0.2",
            "a ≤ L/500",
        ),
        assumptions=("The taut-string frequency ignores sag and bending stiffness.",),
        limitations=(
            "This is a screening against the rules of EN 1993-1-11 8.3. It does not predict amplitudes; "
            "wind-rain, vortex and galloping response need a specialist study or monitoring.",
        ),
        sources=(EN_1993_1_11, STRING),
        related=("mechanical/G-9501", "mechanical/G-9503"),
        formula=_formula,
    )
)
