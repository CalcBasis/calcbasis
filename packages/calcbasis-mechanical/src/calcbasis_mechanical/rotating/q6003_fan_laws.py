"""mechanical/Q-6003 — fan laws for speed, size and density."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SIMILARITY, one_of

CALC_ID = "mechanical/Q-6003"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("new_speed", "wanted_flow", "wanted_pressure"))
    size = v["diameter_ratio"]
    heavier = 1.0 if v["new_density"] is None else v["new_density"] / v["density"]
    if given == "new_speed":
        faster = v["new_speed"] / v["speed"]
    elif given == "wanted_flow":
        faster = v["wanted_flow"] / v["flow"] / size**3
    else:
        faster = math.sqrt(v["wanted_pressure"] / v["pressure"] / heavier) / size
    flow, pressure = faster * size**3, (faster * size) ** 2 * heavier
    out = {
        "new_speed_result": faster * v["speed"],
        "new_flow": flow * v["flow"],
        "new_pressure": pressure * v["pressure"],
        "new_power": flow * pressure * v["power"],
        "sound_change": 10.0 * math.log10(flow) + 20.0 * math.log10(pressure),
    }
    if faster * size > 1.2:
        ctx.warn(
            "tip_speed", "The tip speed rises by more than 20 %: ask the maker for the largest safe speed of the wheel."
        )
    if v["motor_power"] is not None:
        out["motor_load"] = out["new_power"] / v["motor_power"]
        if out["motor_load"] > 1.0:
            ctx.warn("motor_overload", "The motor is too small for the new point.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fan laws for speed, size and density",
        version="1.0.0",
        summary="Flow, pressure, shaft power and sound of a fan after a change of speed, wheel diameter or gas density, or the speed that a wanted flow or pressure needs, with the check of the motor.",
        keywords=(
            "fan laws",
            "fan affinity laws",
            "fan speed change",
            "pulley change fan",
            "风机定律",
            "风机相似定律",
            "风机变速",
            "转速换算",
        ),
        inputs=(
            Param(
                "flow", "Flow at the known point.", unit="m**3/h", symbol="Q_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pressure",
                "Total or static pressure at the known point.",
                unit="Pa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "power",
                "Shaft power at the known point.",
                unit="kW",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed", "Speed at the known point.", unit="rpm", symbol="N_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "density",
                "Gas density at the known point.",
                unit="kg/m**3",
                symbol="ρ_1",
                required=False,
                default=1.2,
                default_reason="standard air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "new_speed",
                "New speed.",
                unit="rpm",
                symbol="N_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_flow",
                "Flow that the same system shall carry, for the speed.",
                unit="m**3/h",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_pressure",
                "Pressure that is wanted at the like point, for the speed.",
                unit="Pa",
                symbol="p_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter_ratio",
                "New over old diameter of a wheel of the same shape.",
                symbol="r_D",
                required=False,
                default=1.0,
                default_reason="same wheel",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "new_density",
                "New gas density.",
                unit="kg/m**3",
                symbol="ρ_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_power",
                "Rated power of the motor.",
                unit="kW",
                symbol="P_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("new_speed_result", "New speed.", "rpm", "N_2"),
            Output("new_flow", "New flow.", "m**3/h", "Q_2"),
            Output("new_pressure", "New pressure.", "Pa", "p_2"),
            Output("new_power", "New shaft power.", "kW", "P_2"),
            Output("sound_change", "Change of the sound power level, by a common rule.", "dB", "ΔL"),
            Output("motor_load", "New shaft power over the rated power of the motor.", "1", "y"),
        ),
        formulas=(
            "Q_2 = Q_1·(N_2/N_1)·r_D³",
            "p_2 = p_1·(N_2/N_1)²·r_D²·ρ_2/ρ_1",
            "P_2 = P_1·(N_2/N_1)³·r_D⁵·ρ_2/ρ_1",
            "ΔL = 10·lg(Q_2/Q_1) + 20·lg(p_2/p_1)",
        ),
        assumptions=(
            "The efficiency stays the same at like points of the curve.",
            "The system resistance grows with the square of the flow, so the fan stays at its like point.",
        ),
        limitations=(
            "Systems with a fixed pressure, such as filters with control or pressurised rooms, move the fan to another point: use the curve.",
            "Large changes of the pressure ratio, above about 1.1, need the compressibility of the gas.",
            "The sound follows only roughly.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-339",
            "mechanical/Q-1108",
            "mechanical/Q-6004",
            "mechanical/V-9406",
        ),
        formula=_formula,
    )
)
