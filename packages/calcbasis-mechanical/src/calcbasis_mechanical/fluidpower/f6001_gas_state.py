"""mechanical/F-6001 — change of state of air or nitrogen."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import ESPOSITO_AIR, KELVIN
from ._common import MECHANICS
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6001"
_STATE = ("pressure_2", "volume_2", "temperature_2")

SULLIVAN_15 = Source(
    title="Worked examples of chapter 15, Basics of pneumatics, of J. Sullivan, Fluid Power: Theory and Applications, "
    "4th ed.",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_Theory_&_Applications_by_J._Sullivan,_4th_Edition/"
    "Chapter_No_15.ipynb",
    note="Examples 15.1 to 15.4 (gas laws) were read in the companion notebook; the book itself was not read.",
)


def _pressure(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description + " Gauge pressure; negative for a vacuum.",
        unit="bar",
        symbol=symbol,
        soft_max=350.0,
        range_reason="above this the gas is far from an ideal gas; check the unit",
        **kwargs,
    )


def _temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=-KELVIN, hard_min_exclusive=True, **kwargs)


def _polytropic(v, given: str, p1: float, v1: float, t1: float, n: float) -> tuple[float, float, float]:
    if (given == "pressure_2" and n == 0.0) or (given == "temperature_2" and n == 1.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with the exponent {n:g} the {given[:-2]} stays the same, so it does not fix the new state.",
            hint="Give volume_2 instead.",
        )
    if given == "volume_2":
        ratio = v1 / v["volume_2"]
    elif given == "pressure_2":
        ratio = ((v["pressure_2"] + v["atmospheric_pressure"]) / p1) ** (1.0 / n)
    else:
        ratio = ((v["temperature_2"] + KELVIN) / t1) ** (1.0 / (n - 1.0))
    return p1 * ratio**n, v1 / ratio, t1 * ratio ** (n - 1.0)


def _formula(v, ctx):
    p1 = v["pressure_1"] + v["atmospheric_pressure"]
    v1, t1, n = v["volume_1"], v["temperature_1"] + KELVIN, v["polytropic_exponent"]
    given = [k for k in _STATE if v[k] is not None]
    if len(given) != (2 if n is None else 1):
        raise CalcError(
            "missing_input" if len(given) < (2 if n is None else 1) else "invalid_value",
            f"{CALC_ID}: give two of {', '.join(_STATE)}, or one of them together with polytropic_exponent.",
            hint="Exponent 1: slow change at constant temperature; 1.4: fast change without heat; 0: constant pressure.",
        )
    if p1 <= 0.0 or (v["pressure_2"] is not None and v["pressure_2"] + v["atmospheric_pressure"] <= 0.0):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: an absolute pressure must be positive. No result is returned.",
            hint="Give gauge pressures; a full vacuum is -1.013 bar.",
        )
    if n is None:
        p2 = None if v["pressure_2"] is None else v["pressure_2"] + v["atmospheric_pressure"]
        v2 = v["volume_2"]
        t2 = None if v["temperature_2"] is None else v["temperature_2"] + KELVIN
        if p2 is None:
            p2 = p1 * v1 / v2 * t2 / t1
        elif v2 is None:
            v2 = v1 * p1 / p2 * t2 / t1
        else:
            t2 = t1 * p2 * v2 / (p1 * v1)
    else:
        p2, v2, t2 = _polytropic(v, given[0], p1, v1, t1, n)
    out = {
        "final_pressure": p2 - v["atmospheric_pressure"],
        "final_absolute_pressure": p2,
        "final_volume": v2,
        "final_temperature": t2 - KELVIN,
        "compression_ratio": v1 / v2,
    }
    if n is not None:
        # 1 bar·L = 0.1 kJ
        work = p1 * v1 * math.log(v2 / v1) if n == 1.0 else (p1 * v1 - p2 * v2) / (n - 1.0)
        out["work"] = 0.1 * work
    if max(p1, p2) > 200.0:
        ctx.warn(
            "real_gas",
            "Above about 200 bar air and nitrogen take more room than an ideal gas; the result is a rough value there.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas change of state: pressure, volume and temperature of air or nitrogen",
        version="1.0.0",
        summary=(
            "New pressure, volume or temperature of a closed amount of air or nitrogen by the ideal gas law: at "
            "constant temperature, pressure or volume, for a fast change without heat, or for any polytropic change, "
            "with the work of the gas. For accumulators, cylinders and receivers."
        ),
        keywords=(
            "gas law",
            "Boyle",
            "Charles",
            "Gay-Lussac",
            "general gas law",
            "isothermal compression",
            "adiabatic compression",
            "polytropic",
            "nitrogen pressure",
            "气体状态方程",
            "等温变化",
            "绝热压缩",
            "多变过程",
            "玻意耳定律",
            "氮气压力",
        ),
        inputs=(
            _pressure("pressure_1", "Pressure in the first state.", "p_1"),
            positive("volume_1", "Volume in the first state.", "L", "V_1"),
            _temperature(
                "temperature_1",
                "Temperature in the first state.",
                "T_1",
                required=False,
                default=20.0,
                default_reason="room temperature; it does not matter when the temperature stays the same",
            ),
            _pressure("pressure_2", "Pressure in the second state.", "p_2", required=False),
            positive("volume_2", "Volume in the second state.", "L", "V_2", required=False),
            _temperature("temperature_2", "Temperature in the second state.", "T_2", required=False),
            Param(
                "polytropic_exponent",
                "Exponent of the change when only one value of the second state is known: 1 at constant temperature, "
                "1.4 without heat exchange, 0 at constant pressure.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_max=5.0,
                soft_max=1.7,
                range_reason="air and nitrogen at moderate pressure lie between 1 and 1.4",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("final_pressure", "Gauge pressure in the second state.", "bar", "p_2"),
            Output("final_absolute_pressure", "Absolute pressure in the second state.", "bar", "p_2abs"),
            Output("final_volume", "Volume in the second state.", "L", "V_2"),
            Output("final_temperature", "Temperature in the second state.", "degC", "T_2"),
            Output("work", "Work the gas gives off; negative when it is compressed.", "kJ", "W"),
            Output("compression_ratio", "First volume over second volume.", "1", "r"),
        ),
        formulas=(
            "p_1·V_1/T_1 = p_2·V_2/T_2 (absolute pressures, T in kelvin)",
            "p_2 = p_1·(V_1/V_2)^n, T_2 = T_1·(V_1/V_2)^(n − 1)",
            "W = (p_1·V_1 − p_2·V_2)/(n − 1), for n = 1: W = p_1·V_1·ln(V_2/V_1)",
            "r = V_1/V_2",
        ),
        assumptions=("Ideal gas, no gas is added or lost.",),
        limitations=(
            "Water vapour that condenses is not counted.",
            "At high pressure the real behaviour of nitrogen matters for accumulators.",
        ),
        sources=(ESPOSITO_AIR, SULLIVAN_15, MECHANICS),
        related=("mechanical/F-6101", "mechanical/F-6005", "mechanical/F-9001", "mechanical/P-401"),
        formula=_formula,
    )
)
