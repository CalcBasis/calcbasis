"""mechanical/N-7110 — flow capacity of a steam control valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MEASURES_CONTROL_VALVE

CALC_ID = "mechanical/N-7110"


def _formula(v, ctx):
    inlet, outlet = v["inlet_pressure"] * 1000.0, v["outlet_pressure"] * 1000.0
    if outlet >= inlet:
        raise CalcError(
            "out_of_scope",
            "The pressure behind the valve is not lower than the pressure in front of it.",
            hint="Give both pressures as absolute pressures, with the one behind the valve the lower of the two.",
        )
    temperature = v["steam_temperature"] + 273.15
    ratio = outlet / inlet
    critical = ratio <= 0.5
    if critical:
        density = v["critical_density"]
        if density is None:
            density = 0.5 * inlet / (461.5 * temperature)
        capacity = 14.14 * v["steam_flow"] / math.sqrt(density * inlet)
    else:
        density = v["outlet_density"]
        if density is None:
            density = outlet / (461.5 * temperature)
        capacity = 10.0 * v["steam_flow"] / math.sqrt(density * (inlet - outlet))
    if (critical and v["critical_density"] is None) or (not critical and v["outlet_density"] is None):
        ctx.warn("ideal_gas", "The density was worked out as an ideal gas, which is a few percent off near saturation.")
    return {
        "flow_capacity": capacity,
        "selected_capacity": capacity * v["margin"],
        "cv": 1.167 * capacity,
        "pressure_ratio": ratio,
        "critical": 1.0 if critical else 0.0,
        "pressure_drop": (inlet - outlet) / 1000.0,
        "density_used": density,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flow capacity of a steam control valve, with the critical flow of the technical measures",
        version="1.0.0",
        summary=(
            "Flow capacity a control valve on steam needs after clause 11.3.3 of the technical measures: one form "
            "while the pressure behind the valve stays over half of the pressure in front of it, and another once "
            "it falls to half or below, where the flow goes critical and no longer grows when the pressure behind "
            "it falls further."
        ),
        keywords=(
            "steam control valve",
            "flow capacity Kv of steam",
            "critical flow of a valve",
            "choked steam valve",
            "Cv of a steam valve",
            "蒸汽调节阀",
            "流通能力",
            "临界流动",
            "超临界",
            "阀门口径",
        ),
        inputs=(
            Param(
                "steam_flow",
                "Steam the valve has to pass.",
                unit="kg/h",
                symbol="G_q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure in front of the valve.",
                unit="kPa",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure behind the valve, which is the pressure of the condensate side.",
                unit="kPa",
                symbol="P_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "steam_temperature",
                "Temperature of the steam in front of the valve, which is the saturation temperature at that pressure.",
                unit="degC",
                symbol="t_1",
                hard_min=50.0,
                hard_max=350.0,
            ),
            Param(
                "outlet_density",
                "Density of the steam behind the valve, at the pressure behind it and the temperature in front. Left out, it is worked out as an ideal gas.",
                unit="kg/m**3",
                symbol="ρ_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "critical_density",
                "Density of the steam at half of the pressure in front and the temperature in front. Left out, it is worked out as an ideal gas.",
                unit="kg/m**3",
                symbol="ρ_2c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "margin",
                "How much larger than the result the valve that is chosen should be.",
                unit="1",
                symbol="k_m",
                hard_min=1.0,
                hard_max=2.0,
                default=1.1,
                default_reason="a valve just over the result, as the clause asks",
            ),
        ),
        outputs=(
            Output("flow_capacity", "Flow capacity the valve needs.", "m**3/h", "K_v"),
            Output("selected_capacity", "Capacity of the valve to look for, with the margin.", "m**3/h", "K_s"),
            Output("cv", "The same capacity in the American form, Cv = 1.167·Kv.", "1", "C_v"),
            Output("pressure_ratio", "Pressure behind the valve over the pressure in front of it.", "1", "r"),
            Output("critical", "1 when the flow is critical, 0 when it is not.", "1", "c"),
            Output("pressure_drop", "Pressure the valve takes.", "kPa", "ΔP"),
            Output("density_used", "Density the capacity was worked out with.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "K_v = 10·G_q/√[ρ_2·(P_1 − P_2)] while P_2 > 0.5·P_1, with the pressures in Pa",
            "K_v = 14.14·G_q/√(ρ_2c·P_1) once P_2 ≤ 0.5·P_1",
            "C_v = 1.167·K_v",
            "ρ = p/(R·T) with R = 461.5 J/(kg·K) when no density is given",
        ),
        assumptions=(
            (
                "The steam in front of the valve is dry and saturated at the pressure that is given, so its "
                "temperature is the saturation temperature."
            ),
            (
                "The steam keeps that temperature as it goes through the valve, which is what the clause assumes when "
                "it reads both densities at that temperature."
            ),
            ("Where no density is given, the steam is taken as an ideal gas with a gas constant of 461.5 J/(kg·K)."),
        ),
        limitations=(
            (
                "The ideal gas law gives a density a few percent under the real one near saturation, and the capacity "
                "a few percent over. Where it matters, read both densities from steam tables and give them."
            ),
            (
                "The capacity that comes out is the one the valve needs wide open. Clause 11.3.3 asks for a valve "
                "just over it, one size up where the sizes allow."
            ),
            "A valve on steam has to close tightly, so clause 11.3.4 asks for a single seated valve.",
            (
                "The noise and the wear of a valve that runs critical are not in the calculation, and they often "
                "decide the choice."
            ),
        ),
        sources=(MEASURES_CONTROL_VALVE,),
        related=(
            "mechanical/N-7108",
            "mechanical/N-7109",
            "mechanical/P-401",
            "mechanical/N-7205",
        ),
        formula=_formula,
    )
)
