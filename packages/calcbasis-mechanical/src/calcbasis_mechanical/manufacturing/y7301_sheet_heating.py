"""mechanical/Y-7301 — heating time of a sheet for thermoforming."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_THERMO, RADIATION, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-7301"


STEFAN = 5.670374419e-8  # W/(m²·K⁴)


def _integral(temperature: float, heater: float) -> float:
    """Integral of dT/(H⁴ − T⁴) from zero."""
    x = temperature / heater
    return (2.0 * math.atanh(x) + 2.0 * math.atan(x)) / (4.0 * heater**3)


def _formula(v, ctx):
    start, end = v["start_temperature"] + 273.15, v["forming_temperature"] + 273.15
    if end <= start:
        raise scope_error(CALC_ID, "the sheet is already at the forming temperature.", "Check the temperatures.")
    faces = 1.0 if v["sides"] == "one" else 2.0
    capacity = 1000.0 * v["density"] * v["specific_heat"] * v["thickness"]  # J/(m²·K)
    radiant = ("heater_temperature", "exchange_factor")
    if v["heat_flux"] is not None:
        reject_unused(CALC_ID, v, radiant, "a given heat flux")
        first = last = 1000.0 * v["heat_flux"]
        time = capacity * (end - start) / (faces * first)
    else:
        need(CALC_ID, v, radiant, "a heating time without heat_flux")
        heater = v["heater_temperature"] + 273.15
        if heater <= end:
            raise scope_error(CALC_ID, "the heater is not hotter than the sheet at the end.", "Raise the heater.")
        strength = v["exchange_factor"] * STEFAN
        first, last = (strength * (heater**4 - t**4) for t in (start, end))
        time = capacity / (faces * strength) * (_integral(end, heater) - _integral(start, heater))
    lag = 0.0
    if v["conductivity"] is not None:
        lag = last * v["thickness"] / 1000.0 / (2.0 * faces * v["conductivity"])
        if lag > 0.25 * (end - start):
            ctx.warn("cold_middle", "The middle lags far behind the face: heat more slowly or from both sides.")
    return {
        "heating_time": time,
        "start_flux": first / 1000.0,
        "end_flux": last / 1000.0,
        "sheet_heat": capacity * (end - start) / 1000.0,
        "lag": lag,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heating time of a sheet for thermoforming",
        version="1.0.0",
        summary="Time to heat a plastic sheet to its forming temperature with infrared heaters of known temperature or with a known heat flux, from one or both sides, and the lag of the middle behind the face.",
        keywords=(
            "thermoforming",
            "sheet heating",
            "heating time",
            "infrared heater",
            "radiation",
            "热成形",
            "吸塑",
            "片材加热",
            "加热时间",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density", "Density of the plastic.", unit="g/cm**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat of the plastic.",
                unit="kJ/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature of the sheet at the start.",
                unit="degC",
                symbol="T_0",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "forming_temperature",
                "Mean temperature wanted.",
                unit="degC",
                symbol="T_f",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("sides", "Heated from one or both sides.", kind="choice", choices=("one", "both")),
            Param(
                "heat_flux",
                "Net heat flux into each heated face; leave out if the heater is given.",
                unit="kW/m**2",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heater_temperature",
                "Temperature of the heater.",
                unit="degC",
                symbol="T_h",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "exchange_factor",
                "Net radiation over that between two black surfaces.",
                symbol="ε_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "conductivity",
                "Thermal conductivity, for the lag of the middle.",
                unit="W/(m*K)",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heating_time", "Heating time.", "s", "τ"),
            Output("start_flux", "Heat flux into a face at the start.", "kW/m**2", "q_0"),
            Output("end_flux", "Heat flux into a face at the end.", "kW/m**2", "q_1"),
            Output("sheet_heat", "Heat stored per area of sheet.", "kJ/m**2", "H_A"),
            Output(
                "lag",
                "Face less coldest place at the end, steady heating; zero without conductivity.",
                "delta_degC",
                "ΔT_m",
            ),
        ),
        formulas=(
            "τ = ρ·c·t·(T_f − T_0)/(n·q) (given flux, n faces)",
            "τ = ρ·c·t/(n·ε_e·σ)·[Φ(T_f) − Φ(T_0)], Φ(T) = (ln((T_h + T)/(T_h − T)) + 2·arctan(T/T_h))/(4·T_h³), T in K",
            "ΔT_m = q_1·t/(2·λ) from one side, q_1·t/(4·λ) from both",
        ),
        assumptions=(
            "The sheet has one mean temperature and takes up the radiation at its faces.",
            "No heat is lost to the air; with one-sided heating the back is insulated.",
        ),
        limitations=(
            "Thin or clear sheets let part of the radiation through; the exchange factor must include that.",
            "Heat to melt crystals is not included unless it is spread into the specific heat.",
            "The face must not exceed the temperature at which the plastic breaks down.",
        ),
        sources=(
            RADIATION,
            MIT_THERMO,
        ),
        related=(
            "mechanical/Y-7302",
            "mechanical/H-4002",
        ),
        formula=_formula,
    )
)
