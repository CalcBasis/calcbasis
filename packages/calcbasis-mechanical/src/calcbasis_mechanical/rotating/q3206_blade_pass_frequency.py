"""mechanical/Q-3206 — blade pass frequency and speed harmonics."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import KINEMATICS

CALC_ID = "mechanical/Q-3206"


def _formula(v, ctx):
    one = v["speed"] / 60.0
    blade = one * v["blades"]
    out = {
        "speed_frequency": one,
        "second_harmonic": 2.0 * one,
        "blade_frequency": blade,
        "blade_second": 2.0 * blade,
        "blade_third": 3.0 * blade,
    }
    natural = v["natural_frequency"]
    if natural is not None:
        near = min(out.values(), key=lambda f: abs(f - natural) / f)
        gap = abs(natural - near) / near
        out.update(nearest_excitation=near, separation=gap, resonance_speed=60.0 * natural / v["blades"])
        if gap < 0.1:
            ctx.warn(
                "near_resonance",
                f"The natural frequency lies within {100.0 * gap:.2g} % of an excitation at {near:.4g} Hz.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blade pass frequency and speed harmonics",
        version="1.0.0",
        summary="Running speed frequency, blade pass frequency and their harmonics of a pump, fan or compressor, with the distance to a natural frequency of pipe, casing or structure.",
        keywords=(
            "blade pass frequency",
            "vane pass frequency",
            "BPF",
            "running speed harmonics",
            "resonance check pump",
            "叶片通过频率",
            "转频",
            "倍频",
            "共振检查",
            "振动频谱",
        ),
        inputs=(
            Param("speed", "Speed of the shaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("blades", "Number of blades of the impeller.", symbol="z", hard_min=1.0, whole=True, hard_max=400.0),
            Param(
                "natural_frequency",
                "Natural frequency to compare with.",
                unit="Hz",
                symbol="f_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_frequency", "Frequency of the running speed.", "Hz", "f_1"),
            Output("second_harmonic", "Twice the running speed.", "Hz", "f_2"),
            Output("blade_frequency", "Blade pass frequency.", "Hz", "f_B"),
            Output("blade_second", "Twice the blade pass frequency.", "Hz", "f_2B"),
            Output("blade_third", "Three times the blade pass frequency.", "Hz", "f_3B"),
            Output("nearest_excitation", "Of these five the one nearest to the natural frequency.", "Hz", "f_x"),
            Output("separation", "Distance to it over the excitation.", "1", "s_f"),
            Output(
                "resonance_speed", "Speed at which the blade pass frequency meets the natural frequency.", "rpm", "N_r"
            ),
        ),
        formulas=(
            "f_1 = N/60, f_2 = 2·f_1",
            "f_B = z·N/60, f_2B = 2·f_B, f_3B = 3·f_B",
            "s_f = |f_n − f_x|/f_x",
            "N_r = 60·f_n/z",
        ),
        assumptions=("The blades are evenly spaced.",),
        limitations=(
            "Vanes of the casing, bearings, belts, gears and the electrical supply add frequencies of their own.",
            "The size of the vibration is not calculated.",
        ),
        sources=(KINEMATICS,),
        related=("mechanical/Q-3002",),
        formula=_formula,
    )
)
