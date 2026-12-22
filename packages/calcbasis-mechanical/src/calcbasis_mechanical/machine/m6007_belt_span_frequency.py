"""mechanical/M-6007 — belt tension from the natural frequency of a free span."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-6007"

STRING = Source(
    title="Transverse vibration of a taut string with bending stiffness",
    license_status="own_derivation",
    note="Hinged span at rest: f_n = n/(2·l)·√[(F + n²·π²·EI/l²)/q]. Without bending stiffness this is the ideal string "
    "used by belt tension meters.",
)


def _formula(v, ctx):
    span, mass, order = v["span_length"] / 1000.0, v["mass_per_length"], v["mode"]
    stiff = (order * math.pi / span) ** 2 * v["bending_stiffness"]
    if exactly_one(CALC_ID, v, "frequency", "span_tension") == "frequency":
        frequency = v["frequency"]
        tension = mass * (2.0 * span * frequency / order) ** 2 - stiff
        if tension <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bending stiffness alone gives a higher frequency than {frequency:g} Hz.",
                hint="Check the bending stiffness (N·m²), the free span and the mass per length.",
            )
    else:
        tension = v["span_tension"]
        frequency = order / (2.0 * span) * math.sqrt((tension + stiff) / mass)
    share = stiff / (tension + stiff)
    if share > 0.1:
        ctx.warn(
            "stiff_span",
            f"Bending stiffness makes up {100.0 * share:.3g} % of the restoring force. The result depends on how the belt "
            "is held at the pulleys; measure on a longer span.",
        )
    return {
        "span_tension_result": tension,
        "frequency_result": frequency,
        "string_tension": mass * (2.0 * span * frequency / order) ** 2,
        "wave_speed": math.sqrt(tension / mass),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Belt tension from the span frequency",
        version="1.0.0",
        summary=(
            "Tension of a belt from the frequency at which its free span vibrates after a tap, or the frequency to aim for "
            "when setting a tension, with a correction for the bending stiffness of the belt."
        ),
        keywords=(
            "belt tension meter",
            "belt frequency",
            "span vibration",
            "sonic tension meter",
            "string frequency",
            "natural frequency of a belt",
            "皮带频率",
            "音波张力计",
            "振动频率",
            "初拉力测量",
            "张紧力",
            "弦振动",
        ),
        inputs=(
            positive(
                "span_length",
                "Length of the free span between the points where the belt leaves the pulleys.",
                "mm",
                "l",
            ),
            positive("mass_per_length", "Mass of one belt per length.", "kg/m", "q"),
            positive("frequency", "Measured frequency. Give this or the tension.", "Hz", "f", required=False),
            positive("span_tension", "Tension of the span.", "N", "F", required=False),
            Param(
                "bending_stiffness",
                "Bending stiffness E·I of the belt.",
                unit="N*m**2",
                symbol="EI",
                default=0.0,
                default_reason="belt taken as a string without bending stiffness",
                hard_min=0.0,
            ),
            Param(
                "mode",
                "Order of the vibration: number of half waves in the span.",
                symbol="n",
                default=1.0,
                default_reason="first mode, which a tap excites most",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("span_tension_result", "Tension of the span.", "N", "F"),
            Output("frequency_result", "Frequency of the span.", "Hz", "f"),
            Output("string_tension", "Tension shown by a meter that ignores bending stiffness.", "N", "F_s"),
            Output("wave_speed", "Speed of a transverse wave along the belt.", "m/s", "c"),
        ),
        formulas=(
            "F = 4·q·l²·f²/n² − n²·π²·EI/l²",
            "f = n/(2·l)·√[(F + n²·π²·EI/l²)/q]",
            "F_s = 4·q·l²·f²/n²",
            "c = √(F/q)",
        ),
        assumptions=(
            "The belt is at rest, and the span is hinged where it touches the pulleys.",
            "Small amplitudes, so that the vibration does not stretch the belt.",
        ),
        limitations=(
            "On a running belt the frequency is lower; measure at rest.",
            "In a drive with several belts measure each belt alone.",
            "Turn the drive a few times before measuring, so that both spans carry the same tension.",
        ),
        sources=(STRING,),
        related=("mechanical/M-6001", "mechanical/M-6005"),
        formula=_formula,
    )
)
