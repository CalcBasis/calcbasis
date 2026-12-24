"""mechanical/C-8503 — Depth of a trench that shields against ground vibration (IS 13301)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import is13301, positive

CALC_ID = "mechanical/C-8503"
SCOPE = "Follows IS 13301:1992, clause 8."


def _formula(v, ctx):
    speed = v["shear_wave_speed"]
    if speed is None:
        if v["shear_modulus"] is None or v["density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give shear_wave_speed, or shear_modulus and density.",
                hint="A test on site is best (IS 5249).",
            )
        speed = math.sqrt(1000.0 * v["shear_modulus"] / v["density"])
    length = speed / v["frequency"]
    need = 0.6 * length
    result = {"needed_depth": need, "wave_length": length, "wave_speed": speed}
    depth = v["depth"]
    if depth is not None:
        result |= {"utilization": 100.0 * need / depth, "lowest_frequency": 0.6 * speed / depth}
        if depth < need * (1.0 - 1e-9):
            ctx.warn(
                "too_shallow",
                f"The trench needs {need:.4g} m. With {depth:.4g} m it helps only above {result['lowest_frequency']:.4g} Hz.",
            )
    if need > 6.0:
        ctx.warn(
            "hard_to_build",
            "A trench this deep needs a wall or a filling and is seldom practical. Springs or pads below the machine may work better.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Depth of a trench that shields against ground vibration (IS 13301)",
        version="1.0.0",
        summary="Least depth of an open trench close to a vibrating machine, from the length of the waves in the soil, and the lowest frequency that a given trench can hold back, to IS 13301:1992, clause 8.",
        keywords=(
            "挡住振动的沟",
            "挖沟 挡振动",
            "trench to stop vibration",
            "vibration trench",
            "isolation trench",
            "open trench",
            "wave barrier",
            "Rayleigh wave",
            "active isolation",
            "wavelength",
            "shear wave speed",
            "隔振沟",
            "隔振沟深度",
            "波阻屏障",
            "主动隔振",
            "瑞利波",
            "波长",
            "地面振动",
            "屏障隔振",
            "IS 13301",
        ),
        inputs=(
            positive("frequency", "Lowest frequency of the vibration to hold back.", "Hz", "f"),
            positive("shear_wave_speed", "Shear wave speed of the soil.", "m/s", "v_s", False),
            positive(
                "shear_modulus", "Dynamic shear modulus of the soil, if the speed is not known.", "MPa", "G", False
            ),
            positive("density", "Density of the soil, for the shear modulus.", "t/m**3", "ρ", False),
            positive("depth", "Depth of the trench, to check it.", "m", "H", False),
        ),
        outputs=(
            Output("needed_depth", "Least depth of the trench.", "m", "H_min"),
            Output("wave_length", "Length of the waves.", "m", "L"),
            Output("wave_speed", "Shear wave speed.", "m/s", "v_s"),
            Output("utilization", "Needed over given depth.", "percent", "η"),
            Output("lowest_frequency", "Lowest frequency that the given trench can hold back.", "Hz", "f_min"),
        ),
        formulas=(
            "v_s = √(G/ρ)",
            "L = v_s/f",
            "H_min = 0.6·L",
            "f_min = 0.6·v_s/H",
        ),
        assumptions=(
            "The trench is open and stands close around the source (active isolation).",
            "The length of the Rayleigh wave counts as equal to that of the shear wave. It is a little shorter, so the depth is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The standard has no number for how much the vibration falls, and no rule for a trench at the building that is to be protected.",
            "A trench that fills with water or soil loses its effect.",
            "The sides must be safe against collapse, and the trench must not weaken the foundations next to it.",
        ),
        sources=(is13301("8", "Depth of a trench for active isolation."),),
        related=(
            "mechanical/C-8501",
            "mechanical/C-8502",
        ),
        formula=_formula,
    )
)
