"""mechanical/H-3003 — forced convection on a cylinder in cross flow."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_CYLINDER, FLUID, FLUID_TEMPERATURE, need_range, prandtl

CALC_ID = "mechanical/H-3003"


def _nusselt(re: float, pr: float) -> float:
    if re * pr <= 0.2:
        return 1.0 / (0.8237 - math.log(math.sqrt(re * pr)))
    base = 0.62 * math.sqrt(re) * pr ** (1.0 / 3.0) / (1.0 + (0.4 / pr) ** (2.0 / 3.0)) ** 0.25
    if 4e4 < re < 4e5:
        return 0.3 + base * (1.0 + math.sqrt(re / 282000.0))
    return 0.3 + base * (1.0 + (re / 282000.0) ** 0.625) ** 0.8


def _formula(v, ctx):
    d, k, rise = v["diameter"] / 1000.0, v["conductivity"], v["surface_temperature"] - v["fluid_temperature"]
    if (v["velocity"] is None) == (v["heat_loss"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give velocity or heat_loss.", hint="Give one of the two.")
    pr = prandtl(v)
    need_range(CALC_ID, "the Prandtl number", pr, 0.001, 1e5)
    scale = v["density"] * d / (v["dynamic_viscosity"] / 1000.0)
    if v["velocity"] is not None:
        re = scale * v["velocity"]
        need_range(CALC_ID, "the Reynolds number", re, 1e-4, 1e7)
    else:
        if rise <= 0.0:
            raise scope_error(CALC_ID, "a heat loss needs a surface warmer than the stream.", "Check the temperatures.")
        wanted = v["heat_loss"] / (math.pi * k * rise)
        low, high = 0.2001 / pr, 4e4
        if not (low < high and _nusselt(low, pr) <= wanted <= _nusselt(high, pr)):
            raise scope_error(
                CALC_ID,
                f"no speed with Pe above 0.2 and Re up to 40 000 gives a Nusselt number of {wanted:.4g}.",
                "Check the heat loss, the diameter and the temperatures.",
            )
        for _ in range(200):
            re = math.sqrt(low * high)
            low, high = (re, high) if _nusselt(re, pr) < wanted else (low, re)
    nu = _nusselt(re, pr)
    h = nu * k / d
    return {
        "reynolds": re,
        "prandtl": pr,
        "nusselt": nu,
        "coefficient": h,
        "stream_velocity": re / scale,
        "heat_flux": h * rise,
        "loss_per_length": h * rise * math.pi * d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder, pipe or wire in cross flow: convection coefficient or air speed",
        version="1.0.0",
        summary=(
            "Mean coefficient and heat loss of a pipe, rod or wire across a stream, or the speed of the stream "
            "from the heat that keeps a wire warm, as in a hot-wire anemometer."
        ),
        keywords=(
            "cylinder in crossflow Nusselt number",
            "Churchill Bernstein",
            "wind on a pipe coefficient",
            "hot wire anemometer",
            "wire cooled by air",
            "横掠圆柱",
            "外掠单管",
            "管道风吹换热系数",
            "热线风速仪",
            "导线风冷",
        ),
        inputs=(
            positive("diameter", "Outside diameter.", "mm", "D"),
            positive("velocity", "Speed of the stream across the axis.", "m/s", "v", required=False),
            positive(
                "heat_loss", "Heat given to the stream per length, in place of the speed.", "W/m", "q_L", required=False
            ),
            temperature("surface_temperature", "Temperature of the surface.", "t_s"),
            FLUID_TEMPERATURE,
            *FLUID,
        ),
        outputs=(
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("nusselt", "Mean Nusselt number.", "1", "Nu"),
            Output("coefficient", "Mean coefficient.", "W/(m**2*K)", "h"),
            Output("stream_velocity", "Speed of the stream.", "m/s", "v_f"),
            Output("heat_flux", "Heat flux from the surface.", "W/m**2", "q_A"),
            Output("loss_per_length", "Heat flow per length.", "W/m", "Q_L"),
        ),
        formulas=(
            "Re = ρ·v_f·D/μ, Pr = μ·c/k, Pe = Re·Pr",
            "Nu_0 = 0.62·√Re·Pr^(1/3)/[1 + (0.4/Pr)^(2/3)]^(1/4)",
            "Pe > 0.2: Nu = 0.3 + Nu_0·[1 + (Re/282 000)^(5/8)]^(4/5)",
            "40 000 < Re < 400 000: Nu = 0.3 + Nu_0·[1 + √(Re/282 000)]",
            "Pe ≤ 0.2: Nu = 1/(0.8237 − ln √Pe)",
            "h = Nu·k/D, q_A = h·(t_s − t_f), Q_L = π·D·q_A",
            "speed wanted: Nu = q_L/(π·k·(t_s − t_f)), solved for Re below 40 000",
        ),
        assumptions=(
            "Long, smooth, round cylinder across an even stream of low turbulence.",
            "Properties are those at the mean of surface and stream temperature.",
        ),
        limitations=(
            "The equations scatter by about 20 %.",
            "A speed can be found up to Re = 40 000, where the two equations do not join.",
            "At very low speed natural convection takes over: compare with mechanical/V-9016.",
        ),
        sources=(AHTT_CYLINDER,),
        related=(
            "mechanical/H-3001",
            "mechanical/V-9016",
            "mechanical/V-9203",
            "mechanical/P-801",
        ),
        formula=_formula,
    )
)
