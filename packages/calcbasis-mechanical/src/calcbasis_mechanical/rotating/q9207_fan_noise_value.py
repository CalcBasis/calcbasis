"""mechanical/Q-9207 — characteristic noise value of a fan in the EU."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FAN_NOISE_VALUE, scope_error

CALC_ID = "mechanical/Q-9207"


LIMIT = 32.0  # dB(A)


def _formula(v, ctx):
    size = v["diameter"] / 1000.0
    tip = math.pi * size * v["speed"] / 60.0
    if tip > 400.0:
        raise scope_error(CALC_ID, "the tip speed is above that of a fan.", "Check diameter and speed.")
    shift = (
        30.0 * math.log10(tip) + 10.0 * math.log10(0.001 * v["flow"] * v["static_pressure"]) - 5.0 * math.log10(size)
    )
    value = v["power_level"] - shift
    out = {
        "noise_value": value,
        "tip_speed": tip,
        "largest_power_level": LIMIT + shift,
        "reserve": LIMIT - value,
    }
    quiet = value <= LIMIT + 1e-9
    if v["fan_type"] != "axial":
        out["low_noise_fan"] = 0
        ctx.warn("not_axial", "Only an axial fan can count as a low noise fan in the regulation.")
    elif v["electric_power"] is not None:
        out["low_noise_fan"] = int(quiet and v["electric_power"] >= 10.0)
        if v["electric_power"] < 10.0:
            ctx.warn("small_fan", "Below 10 kW of electric power a fan does not count as a low noise fan.")
    if not quiet:
        ctx.warn("above_limit", "The value is above the 32 dB(A) of a low noise fan.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic noise value of a fan in the EU",
        version="1.0.0",
        summary="Characteristic noise emission value of a fan after Regulation (EU) 2024/1834 from its sound power, tip speed, flow, static pressure and diameter, the check whether it counts as a low noise fan, and the sound power that the limit allows.",
        keywords=(
            "low noise fan",
            "characteristic noise emission value",
            "EU 2024/1834",
            "ecodesign fan",
            "axial fan noise",
            "sound power level",
            "低噪声风机",
            "特征噪声值",
            "欧盟生态设计",
            "轴流风机",
            "声功率级",
            "风机噪声",
        ),
        inputs=(
            Param(
                "power_level",
                "Sound power level of the impeller at the best efficiency point, A-weighted.",
                unit="dB",
                symbol="L_W",
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param("diameter", "Impeller diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Speed at the best efficiency point.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow at the best efficiency point.",
                unit="m**3/s",
                symbol="q_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "static_pressure",
                "Fan static pressure at the best efficiency point.",
                unit="Pa",
                symbol="p_fs",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("fan_type", "Direction of the flow through the impeller.", kind="choice", choices=("axial", "other")),
            Param(
                "electric_power",
                "Electric input power at the best efficiency point.",
                unit="kW",
                symbol="P_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("noise_value", "Characteristic noise emission value.", "dB", "L"),
            Output("tip_speed", "Tip speed.", "m/s", "u"),
            Output("largest_power_level", "Sound power level at which the value is 32 dB.", "dB", "L_Wz"),
            Output("reserve", "Limit of 32 dB less the value.", "dB", "ΔL"),
            Output("low_noise_fan", "1 when the fan meets the definition of a low noise fan, else 0.", "1", "J"),
        ),
        formulas=(
            "L = L_W − 30·lg u − 10·lg(0.001·q_v·p_fs) + 5·lg D",
            "u = π·D·n",
            "J = 1 when axial, P_e ≥ 10 kW and L ≤ 32 dB",
        ),
        assumptions=(
            "All values belong to the best efficiency point.",
            "The sound power level refers to 1 pW and is that of the impeller.",
        ),
        limitations=(
            "The regulation sets out how the values are measured; this only evaluates the formula.",
            "The tolerance of 3 dB in the regulation is for market checks by the authorities and not for the maker.",
            "The noise in a room or outdoors needs its own calculation.",
        ),
        sources=(FAN_NOISE_VALUE,),
        related=(
            "mechanical/Q-9202",
            "mechanical/Q-6112",
            "mechanical/Q-9204",
        ),
        formula=_formula,
    )
)
