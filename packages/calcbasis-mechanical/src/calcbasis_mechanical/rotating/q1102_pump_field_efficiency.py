"""mechanical/Q-1102 — efficiency of a pump set from field measurements."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, G, scope_error

CALC_ID = "mechanical/Q-1102"


def _formula(v, ctx):
    three = [v[n] for n in ("voltage", "current", "power_factor")]
    if v["electrical_power"] is not None:
        if any(x is not None for x in three):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give electrical_power or the three electrical readings, not both.",
                hint="A measured power needs no voltage, current or power factor.",
            )
        electrical = v["electrical_power"]
    elif any(x is None for x in three):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give electrical_power, or voltage, current and power_factor.",
            hint="A power meter is better than the three readings, because the power factor falls at part load.",
        )
    else:
        electrical = math.sqrt(3.0) * three[0] * three[1] * three[2] / 1000.0
    hydraulic = v["density"] * G * v["flow"] / 3600.0 * v["head"] / 1000.0
    overall = hydraulic / electrical
    if overall > 1.0:
        raise scope_error(
            CALC_ID,
            f"the liquid would take up {overall:.3g} times the electrical input.",
            "Check the flow meter, the gauges and the power reading.",
        )
    out = {
        "overall_efficiency": overall,
        "hydraulic_power": hydraulic,
        "electrical_input": electrical,
        "energy_per_volume": electrical / v["flow"],
    }
    if v["motor_efficiency"] is not None:
        shaft = electrical * v["motor_efficiency"] * v["drive_efficiency"]
        if hydraulic > shaft:
            raise scope_error(
                CALC_ID, "the pump would be more than 100 % efficient.", "Check the readings and the motor efficiency."
            )
        out["shaft_power"] = shaft
        out["pump_efficiency"] = hydraulic / shaft
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Efficiency of a pump set from field measurements",
        version="1.0.0",
        summary="Overall efficiency of a running pump set from measured flow, head and electrical input, with the efficiency of the pump alone when that of the motor is known, and the energy per cubic metre.",
        keywords=(
            "pump field test",
            "wire to water efficiency",
            "measured pump efficiency",
            "pump energy audit",
            "specific energy pumping",
            "泵现场测试",
            "机组效率",
            "泵效率实测",
            "节能诊断",
            "吨水电耗",
        ),
        inputs=(
            Param("flow", "Measured flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "head",
                "Total head from the gauges, see mechanical/Q-2302.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "electrical_power",
                "Measured electrical input. Give this, or voltage, current and power factor.",
                unit="kW",
                symbol="P_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage",
                "Voltage between two phases.",
                unit="V",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current",
                "Current in each phase.",
                unit="A",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "power_factor",
                "Power factor of the motor at this load.",
                symbol="cos_φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor at this load, for the efficiency of the pump alone.",
                symbol="η_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of belt, gear and converter together.",
                symbol="η_d",
                required=False,
                default=1.0,
                default_reason="direct drive without a converter",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("overall_efficiency", "Hydraulic power over electrical input.", "1", "η_o"),
            Output("hydraulic_power", "Power given to the liquid.", "kW", "P_h"),
            Output("electrical_input", "Electrical input of the motor.", "kW", "P_1"),
            Output("pump_efficiency", "Efficiency of the pump alone.", "1", "η_p"),
            Output("shaft_power", "Power at the pump shaft.", "kW", "P_s"),
            Output("energy_per_volume", "Electricity per cubic metre.", "kW*hour/m**3", "e_V"),
        ),
        formulas=(
            "P_h = ρ·g·Q·H",
            "P_1 = P_e or √3·U·I·cos_φ",
            "η_o = P_h/P_1",
            "P_s = P_1·η_m·η_d, η_p = P_h/P_s",
            "e_V = P_1/Q",
        ),
        assumptions=(
            "Steady operation while all readings are taken.",
            "Voltage and current are the same in the three phases.",
        ),
        limitations=(
            "The error of the efficiency is at least that of the flow meter.",
            "The power factor and the efficiency of a motor fall at part load; the name plate values hold at full load.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/P-338",
            "mechanical/Q-2302",
        ),
        formula=_formula,
    )
)
