"""mechanical/Q-8307 — leak rate of a vacuum vessel from the pressure rise."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ATMOSPHERE, BALANCE, KELVIN, MOLECULAR, R_GAS

CALC_ID = "mechanical/Q-8307"


M_HELIUM = 4.002602  # g/mol


def _formula(v, ctx):
    rise = v["end_pressure"] - v["start_pressure"]
    if rise <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pressure does not rise.",
            hint="A falling pressure comes from cooling gas or a pump that still runs.",
        )
    leak = v["volume"] * rise / (60.0 * v["duration"])
    if v["end_pressure"] > 0.5 * 1000.0 * ATMOSPHERE:
        ctx.warn("rise_too_high", "Above half the atmospheric pressure the leak slows down; use an earlier reading.")
    out = {
        "leak_rate": leak,
        "leak_rate_mbar": 10.0 * leak,
        "mass_flow": 3.6 * leak * v["molar_mass"] / (R_GAS * (v["temperature"] + KELVIN)),
        "helium_leak_rate": leak * math.sqrt(v["molar_mass"] / M_HELIUM),
        "rise_rate": rise / v["duration"],
    }
    if v["pump_speed"] is not None:
        out["held_pressure"] = 3600.0 * leak / v["pump_speed"]
    if v["allowed_leak_rate"]:
        out["limit_share"] = leak / v["allowed_leak_rate"]
        out["allowed_duration"] = v["volume"] * rise / v["allowed_leak_rate"] / 60.0
        if leak > v["allowed_leak_rate"] * (1.0 + 1e-9):
            ctx.warn("not_tight", "The leak rate is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leak rate of a vacuum vessel from the pressure rise",
        version="1.0.0",
        summary="Leak rate from the pressure rise in a closed vessel, as gas flow and as mass of air, the equal helium leak rate, the limit for the wanted tightness and the pressure that a pump holds against it.",
        keywords=(
            "pressure rise test",
            "leak rate vacuum",
            "rate of rise test",
            "helium leak rate conversion",
            "vacuum tightness",
            "升压法",
            "漏率",
            "保压试验",
            "氦漏率",
            "真空检漏",
        ),
        inputs=(
            Param(
                "volume", "Volume of the closed vessel.", unit="m**3", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "start_pressure", "Absolute pressure at the start of the test.", unit="Pa", symbol="p_1", hard_min=0.0
            ),
            Param(
                "end_pressure",
                "Absolute pressure at the end.",
                unit="Pa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("duration", "Duration of the test.", unit="min", symbol="Δt", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "temperature",
                "Temperature of the gas in the vessel.",
                unit="degC",
                symbol="t",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas that leaks in.",
                unit="g/mol",
                symbol="M",
                required=False,
                default=28.9647,
                default_reason="air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_leak_rate",
                "Largest leak rate allowed.",
                unit="Pa*m**3/s",
                symbol="q_max",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "pump_speed",
                "Pumping speed at the vessel, to find the pressure held.",
                unit="m**3/h",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("leak_rate", "Leak rate.", "Pa*m**3/s", "q_L"),
            Output("leak_rate_mbar", "The same in millibar litres per second.", "mbar*L/s", "q_L"),
            Output("mass_flow", "Mass of the gas that leaks in.", "kg/hour", "m"),
            Output(
                "helium_leak_rate",
                "Leak rate with helium around the vessel, for fine leaks with free molecular flow.",
                "Pa*m**3/s",
                "q_He",
            ),
            Output("rise_rate", "Pressure rise per minute.", "Pa/min", "dp/dt"),
            Output("limit_share", "Leak rate over the allowed one.", "1", "r_q"),
            Output("held_pressure", "Pressure that the pump holds against the leak.", "Pa", "p_b"),
            Output("allowed_duration", "Least time of this rise that the allowed leak would take.", "min", "t_a"),
        ),
        formulas=(
            "q_L = V·(p_2 − p_1)/Δt",
            "m = q_L·M/(R·T)",
            "q_He = q_L·√(M/M_He)",
            "p_b = q_L/S, t_a = V·(p_2 − p_1)/q_max",
        ),
        assumptions=(
            "The temperature of the vessel stays the same during the test.",
            "All of the rise comes from leaks; gas from wet or dirty walls counts as a leak.",
        ),
        limitations=(
            "A leak gives a straight rise, gas from the walls one that flattens; plot the pressure to tell them apart.",
            "The change to helium holds for fine leaks only. In coarse ones the flow is viscous and helium leaks little faster than air.",
        ),
        sources=(
            BALANCE,
            MOLECULAR,
        ),
        related=(
            "mechanical/Q-8301",
            "mechanical/Q-8303",
            "mechanical/F-9308",
        ),
        formula=_formula,
    )
)
