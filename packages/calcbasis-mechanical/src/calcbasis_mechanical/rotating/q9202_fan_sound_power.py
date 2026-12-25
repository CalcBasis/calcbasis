"""mechanical/Q-9202 — sound power of a fan in the duct."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NOISE_MANUAL, OCTAVES

CALC_ID = "mechanical/Q-9202"


BANDS = OCTAVES[1:]
LARGE = (37.0, 37.0, 36.0, 31.0, 27.0, 20.0, 16.0, 14.0)  # over 30 inches
SMALL = (42.0, 42.0, 40.0, 36.0, 31.0, 25.0, 21.0, 16.0)
FORWARD = (50.0, 50.0, 40.0, 33.0, 33.0, 28.0, 23.0, 18.0)
OFF_PEAK = ((0.90, 0.0), (0.85, 3.0), (0.75, 6.0), (0.65, 9.0), (0.55, 12.0), (0.50, 15.0))
CFM = 0.3048**3 * 60.0  # m³/h
INCH_OF_WATER = 249.0889  # Pa


def weighting(frequency):
    """A-weighting in dB from the poles of the weighting network, zero at 1000 Hz."""

    def response(f):
        a, b, c, d = 20.598997**2, 107.65265**2, 737.86223**2, 12194.217**2
        f2 = f * f
        return d * f2 * f2 / ((f2 + a) * math.sqrt((f2 + b) * (f2 + c)) * (f2 + d))

    return 20.0 * math.log10(response(frequency) / response(1000.0))


def _formula(v, ctx):
    kind = v["fan_type"]
    if kind == "given":
        if v["specific_levels"] is None or v["blade_increment"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: fan_type given needs specific_levels and blade_increment.",
                hint="Take them from the maker or from a table of specific sound power levels.",
            )
        own = {round(row["frequency"]): row["level"] for row in v["specific_levels"]}
        if set(own) != set(BANDS):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: give each octave band from 63 to 8000 Hz once.", hint="Eight rows."
            )
        levels, step, usual = [own[b] for b in BANDS], v["blade_increment"], None
    elif kind == "forward":
        levels, step, usual = list(FORWARD), 2.0, 500
    else:
        if v["wheel_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: backward curved fans need wheel_diameter.",
                hint="Above 762 mm is quieter.",
            )
        levels, step, usual = list(LARGE if v["wheel_diameter"] > 762.0 else SMALL), 3.0, 250
    out = {}
    if v["speed"] is not None and v["blades"] is not None:
        passing = v["speed"] * v["blades"] / 60.0
        out["blade_frequency"] = passing
        band = min(BANDS, key=lambda b: abs(math.log(passing / b)))
        if not 63.0 / math.sqrt(2.0) <= passing <= 8000.0 * math.sqrt(2.0):
            ctx.warn(
                "blade_frequency",
                "The blade passing frequency lies outside the octave bands; the nearest band is used.",
            )
    elif usual is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: fan_type given needs speed and blades.", hint="They set the band of the tone."
        )
    else:
        band = usual
    correction = next(c for share, c in OFF_PEAK if v["efficiency_share"] >= share - 1e-12)
    size = 10.0 * math.log10(v["flow"] / CFM) + 20.0 * math.log10(v["static_pressure"] / INCH_OF_WATER) + correction
    levels = [k + size + (step if b == band else 0.0) for k, b in zip(levels, BANDS, strict=True)]

    def total(values):
        top = max(values)
        return top + 10.0 * math.log10(sum(10.0 ** ((x - top) / 10.0) for x in values))

    if correction > 0.0:
        ctx.warn("off_peak", "Away from its best efficiency the fan is louder; choose a fan that runs closer to it.")
    return out | {
        "overall_level": total(levels),
        "weighted_level": total([x + weighting(b) for x, b in zip(levels, BANDS, strict=True)]),
        "off_peak_correction": correction,
        **{f"level_{b}": x for b, x in zip(BANDS, levels, strict=True)},
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sound power of a fan in the duct",
        version="1.0.0",
        summary="Sound power level that a fan sends into its inlet or outlet duct, in octave bands, overall and A-weighted, from its flow and static pressure, with the increment at the blade passing frequency and the correction away from the best efficiency, by the method of UFC 3-450-01.",
        keywords=(
            "fan sound power level",
            "fan noise",
            "blade frequency increment",
            "specific sound power level",
            "duct noise",
            "风机噪声",
            "声功率级",
            "叶片通过频率",
            "比声功率级",
        ),
        inputs=(
            Param(
                "fan_type",
                "Wheel: backward for airfoil, backward curved and backward inclined blades, forward for forward curved blades, given for your own specific levels.",
                kind="choice",
                choices=("backward", "forward", "given"),
            ),
            Param("flow", "Flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "static_pressure",
                "Static pressure of the fan.",
                unit="Pa",
                symbol="p_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_diameter",
                "Diameter of the wheel, for backward curved fans.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param("blades", "Number of blades.", symbol="z", required=False, hard_min=1.0, whole=True),
            Param(
                "efficiency_share",
                "Static efficiency at the operating point over the best one.",
                symbol="r_η",
                required=False,
                default=1.0,
                default_reason="fan at its best point",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "specific_levels",
                "Your own specific levels per octave band for 1 cfm and 1 inch of water, for fan_type given.",
                kind="table",
                fields=(
                    Param(
                        "frequency",
                        "Middle of the octave band: 63, 125, 250, 500, 1000, 2000, 4000 or 8000 Hz.",
                        unit="Hz",
                        hard_min=63.0,
                        hard_max=8000.0,
                    ),
                    Param("level", "Specific sound power level.", unit="dB", hard_min=-50.0, hard_max=150.0),
                ),
                min_rows=8,
                max_rows=8,
                required=False,
            ),
            Param(
                "blade_increment",
                "Increment in the band of the blade passing frequency, for fan_type given.",
                unit="dB",
                symbol="ΔL_b",
                required=False,
                hard_min=0.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("overall_level", "Sound power level in the inlet or the outlet duct.", "dB", "L_W"),
            Output("weighted_level", "The same with A-weighting, in dB(A).", "dB", "L_WA"),
            Output("blade_frequency", "Blade passing frequency.", "Hz", "f_b"),
            Output("off_peak_correction", "Correction away from the best efficiency.", "dB", "C"),
            Output("level_63", "Level in the octave band of 63 Hz.", "dB", "L_63"),
            Output("level_125", "Level in the octave band of 125 Hz.", "dB", "L_125"),
            Output("level_250", "Level in the octave band of 250 Hz.", "dB", "L_250"),
            Output("level_500", "Level in the octave band of 500 Hz.", "dB", "L_500"),
            Output("level_1000", "Level in the octave band of 1000 Hz.", "dB", "L_1000"),
            Output("level_2000", "Level in the octave band of 2000 Hz.", "dB", "L_2000"),
            Output("level_4000", "Level in the octave band of 4000 Hz.", "dB", "L_4000"),
            Output("level_8000", "Level in the octave band of 8000 Hz.", "dB", "L_8000"),
        ),
        formulas=(
            "L_i = K_i + 10·lg(Q/1 cfm) + 20·lg(p_s/1 inH2O) + ΔL_b + C",
            "f_b = N·z",
            "L_W = 10·lg Σ 10^(L_i/10)",
        ),
        assumptions=(
            "The air enters and leaves the fan evenly.",
            "Inlet and outlet get the same power; both together are 3 dB more.",
        ),
        limitations=(
            "An estimate for planning; use the tested levels of the maker for the design.",
            "Radial and axial wheels are not built in, because the printed tables of the two editions of the manual differ for them.",
            "Bends or dampers right at the fan make it louder.",
        ),
        sources=(NOISE_MANUAL,),
        related=(
            "mechanical/Q-2009",
            "mechanical/Q-9204",
            "mechanical/Q-9205",
            "mechanical/Q-6001",
        ),
        formula=_formula,
    )
)
