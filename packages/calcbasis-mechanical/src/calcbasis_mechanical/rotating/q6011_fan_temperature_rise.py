"""mechanical/Q-6011 — temperature rise of the air in a fan."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE

CALC_ID = "mechanical/Q-6011"


def _formula(v, ctx):
    eta = v["fan_efficiency"]
    if v["motor_position"] == "in_stream":
        eta *= v["motor_efficiency"]
        if v["motor_efficiency"] == 1.0:
            ctx.warn("motor_loss_missing", "The motor is in the stream but no loss was given for it.")
    capacity = v["density"] * v["specific_heat"]
    rise = v["total_pressure"] / (capacity * eta)
    out = {"temperature_rise": rise, "rise_per_kilopascal": 1000.0 * rise / v["total_pressure"]}
    if v["flow"] is not None:
        out["heat"] = v["flow"] / 3600.0 * capacity * rise / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature rise of the air in a fan",
        version="1.0.0",
        summary="Temperature rise that a fan gives the air from its total pressure and efficiency, with the motor inside or outside the air stream, and the heat that it adds.",
        keywords=(
            "fan heat gain",
            "fan temperature rise",
            "motor in air stream",
            "fan heat",
            "duct air heating",
            "风机温升",
            "风机发热",
            "电机在气流中",
            "风管得热",
            "空调送风温升",
        ),
        inputs=(
            Param(
                "total_pressure", "Fan total pressure.", unit="Pa", symbol="p_tF", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "fan_efficiency",
                "Total efficiency of the fan.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of motor and drive.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="motor outside the air stream or its loss not counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_position",
                "outside: the loss of the motor stays in the room. in_stream: it heats the air.",
                kind="choice",
                choices=("outside", "in_stream"),
                required=False,
                default="outside",
                default_reason="belt driven fan",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air of 20 °C at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat of the air.",
                unit="J/(kg*K)",
                symbol="c_p",
                required=False,
                default=1006.0,
                default_reason="dry air at room temperature",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Volume flow, for the heat.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("temperature_rise", "Temperature rise of the air.", "delta_degC", "Δt"),
            Output("heat", "Heat given to the air.", "kW", "q"),
            Output("rise_per_kilopascal", "Temperature rise for each kPa of pressure.", "delta_degC/kPa", "s_t"),
        ),
        formulas=(
            "Δt = p_tF/(ρ·c_p·η), in the stream: Δt = p_tF/(ρ·c_p·η·η_m)",
            "q = Q·ρ·c_p·Δt",
            "s_t = Δt/p_tF",
        ),
        assumptions=(
            "All of the shaft power ends up as heat in the air, that of the pressure by friction in the ducts.",
            "No heat passes through casing and ducts.",
        ),
        limitations=(
            "Right after the fan the air is a little cooler than calculated; the rest follows along the ducts.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-6001",
            "mechanical/D-4109",
        ),
        formula=_formula,
    )
)
