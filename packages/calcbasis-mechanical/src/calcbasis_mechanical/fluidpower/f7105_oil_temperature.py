"""mechanical/F-7105 — oil temperature of a hydraulic tank and the cooling it needs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._heat import HAWE_BALANCE, HAWE_OIL, HAWE_TANK, HEAT_CAPACITY, HEAT_DENSITY
from ._oil import positive

CALC_ID = "mechanical/F-7105"


def _formula(v, ctx):
    ambient, area, u = v["ambient_temperature"], v["tank_area"], v["heat_transfer_coefficient"]
    heat, cooler = v["heat"], v["cooler_power"]
    left = heat - cooler
    if left < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cooler ({cooler:g} kW) takes away more than the heat ({heat:g} kW). No result is returned.",
            hint="A cooler with a thermostat only takes what is needed; leave cooler_power out to get that power.",
        )
    steady = ambient + 1000.0 * left / (u * area)
    out = {"steady_temperature": steady}
    limit = v["maximum_temperature"]
    if limit is not None:
        if limit <= ambient:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the highest oil temperature ({limit:g} °C) must be above the ambient ({ambient:g} °C); "
                "the tank gives off heat only to colder air.",
                hint="Raise the limit, or use a cooler with colder water and size it for the whole heat.",
            )
        tank = u * area * (limit - ambient) / 1000.0
        out["tank_heat"] = tank
        out["required_cooling"] = max(0.0, heat - tank)
        out["required_area"] = 1000.0 * heat / (u * (limit - ambient))
        if steady > limit * (1.0 + 1e-9):
            ctx.warn(
                "oil_too_hot",
                f"Without more cooling the oil settles at {steady:.0f} °C, above the limit of {limit:g} °C.",
            )
    elif steady > 100.0:
        ctx.warn(
            "oil_too_hot",
            f"The oil would settle at {steady:.0f} °C. Hydraulic oil does not stand that; the system needs a cooler.",
        )
    volume, time = v["oil_volume"], v["running_time"]
    if volume is not None:
        capacity = v["density"] * v["specific_heat"] * volume / 1000.0
        constant = capacity / (u * area) / 3600.0
        out["time_constant"] = constant
        if time is not None:
            out["temperature_after_time"] = steady - (steady - ambient) * math.exp(-time / constant)
    elif time is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the temperature after a time needs the oil volume.",
            hint="Give oil_volume, or leave running_time out.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic oil temperature and cooling power of a tank",
        version="1.0.0",
        summary=(
            "Temperature at which the oil of a hydraulic system settles when the tank alone gives off the heat, "
            "T = T_a + P/(U·A), how long that takes, and the cooler power or tank surface needed to keep the oil "
            "below a limit."
        ),
        keywords=(
            "oil temperature",
            "steady temperature",
            "tank cooling",
            "reservoir heat dissipation",
            "oil cooler size",
            "cooling power",
            "heat balance",
            "tank surface",
            "油温",
            "平衡油温",
            "油箱散热",
            "散热面积",
            "冷却功率",
            "冷却器选型",
        ),
        inputs=(
            positive("heat", "Heat set free in the oil, average over the cycle.", "kW", "P_h"),
            positive("tank_area", "Surface of the tank that gives off heat, as a rule the wetted walls.", "m**2", "A"),
            Param("ambient_temperature", "Temperature of the air around the tank.", unit="degC", symbol="T_a"),
            positive(
                "heat_transfer_coefficient",
                "Heat transfer from the oil through the wall to the air: about 11 to 15 W/(m²·K) in still air and 20 "
                "in moving air; less, 6 to 11, where the tank stands badly ventilated.",
                "W/(m**2*K)",
                "U",
                required=False,
                default=11.0,
                default_reason="still air, lower end of the range HAWE gives",
                soft_min=5.0,
                soft_max=40.0,
                range_reason="tanks in air lie between about 6 and 40 W/(m²·K)",
            ),
            Param(
                "maximum_temperature",
                "Highest oil temperature wanted, for the cooler and the surface.",
                unit="degC",
                symbol="T_max",
                required=False,
            ),
            Param(
                "cooler_power",
                "Heat a cooler takes away all the time.",
                unit="kW",
                symbol="P_c",
                required=False,
                default=0.0,
                default_reason="no cooler",
                hard_min=0.0,
            ),
            positive("oil_volume", "Oil in the system, for the time.", "L", "V", required=False),
            positive("running_time", "Time after a cold start, for the temperature reached.", "h", "t", required=False),
            HEAT_DENSITY,
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("steady_temperature", "Oil temperature after a long time.", "degC", "T_s"),
            Output("required_cooling", "Cooler power that keeps the oil at the limit.", "kW", "P_k"),
            Output("tank_heat", "Heat the tank gives off at the limit.", "kW", "P_t"),
            Output("required_area", "Tank surface that would do without a cooler.", "m**2", "A_k"),
            Output("temperature_after_time", "Oil temperature after the running time.", "degC", "T_t"),
            Output("time_constant", "Time to reach 63 % of the rise (with the volume).", "h", "τ"),
        ),
        formulas=(
            "T_s = T_a + (P_h − P_c)/(U·A)",
            "P_t = U·A·(T_max − T_a), P_k = P_h − P_t",
            "A_k = P_h/(U·(T_max − T_a))",
            "τ = ρ·c·V/(U·A)",
            "T_t = T_s − (T_s − T_a)·exp(−t/τ)",
        ),
        assumptions=(
            "The oil has one temperature everywhere and starts at the ambient temperature.",
            "Pipes, cylinders and the steel of the tank take up heat too; leaving them out makes the oil heat up "
            "faster than in reality.",
        ),
        limitations=(
            "The heat transfer coefficient is a rough value; the result is no better than it.",
            "Heat from the sun, a hot machine or an engine next to the tank has to be added.",
        ),
        sources=(HAWE_TANK, HAWE_BALANCE, HAWE_OIL, MECHANICS),
        related=("mechanical/F-7101", "mechanical/F-7207", "mechanical/F-7103"),
        formula=_formula,
    )
)
