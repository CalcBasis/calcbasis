"""mechanical/Q-3306 — temperature of a pump bearing housing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HOUSING_HEAT, scope_error

CALC_ID = "mechanical/Q-3306"


def _formula(v, ctx):
    heat = v["friction_power"] + v["conducted_heat"]
    release = v["heat_transfer"] * v["surface"]
    ambient, limit = v["ambient_temperature"], v["allowed_temperature"]
    natural = ambient + heat / release
    if natural > 1000.0:
        raise scope_error(CALC_ID, "without cooling the housing would pass 1000 °C.", "Check the heat and the surface.")
    out = {"natural_temperature": natural, "heat": heat}
    if limit is None:
        if v["water_rise"] is not None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the cooling water needs allowed_temperature.", hint="Give the limit too."
            )
        return out
    if limit <= ambient:
        raise scope_error(
            CALC_ID, "the allowed temperature is not above that of the air.", "Raise allowed_temperature."
        )
    taken = release * (limit - ambient)
    excess = heat - taken
    if excess <= 1e-9 * taken:
        excess = 0.0
    out |= {
        "air_heat": taken,
        "cooling_power": excess,
        "needed_surface": heat / (v["heat_transfer"] * (limit - ambient)),
    }
    if v["water_rise"] is not None:
        out["water_flow"] = 60000.0 * excess / (997.0 * 4180.0 * v["water_rise"])
    if excess > 0.0:
        ctx.warn("cooling_needed", "The air alone does not keep the housing below the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of a pump bearing housing",
        version="1.0.0",
        summary="Temperature that a bearing housing or its oil reaches from the friction heat and the heat from a hot shaft, and the cooling and water flow that keep it below a limit.",
        keywords=(
            "bearing housing temperature",
            "oil temperature",
            "bearing friction heat",
            "cooling water",
            "hot oil pump",
            "轴承箱温度",
            "油温",
            "轴承发热",
            "冷却水",
            "轴承箱冷却",
        ),
        inputs=(
            Param(
                "friction_power",
                "Friction heat of the bearings, oil rings and shaft seals in the housing.",
                unit="W",
                symbol="P_f",
                hard_min=0.0,
            ),
            Param(
                "conducted_heat",
                "Heat that a hot shaft and casing bring in.",
                unit="W",
                symbol="P_c",
                required=False,
                default=0.0,
                default_reason="cold liquid",
                hard_min=0.0,
            ),
            Param(
                "surface",
                "Outer surface of the housing that gives heat to the air.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_transfer",
                "Heat transfer coefficient from the housing to the air, convection and radiation together.",
                unit="W/(m**2*K)",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_temperature",
                "Air temperature.",
                unit="degC",
                symbol="t_a",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_temperature",
                "Highest temperature of the housing.",
                unit="degC",
                symbol="t_z",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "water_rise",
                "Temperature rise of the cooling water.",
                unit="delta_degC",
                symbol="Δt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("natural_temperature", "Temperature without cooling water.", "degC", "t_o"),
            Output("heat", "Heat that must leave the housing.", "W", "P"),
            Output("air_heat", "Heat that the air takes at the allowed temperature.", "W", "P_a"),
            Output("cooling_power", "Heat that cooling water must take.", "W", "P_w"),
            Output("water_flow", "Cooling water.", "L/min", "q_w"),
            Output("needed_surface", "Surface that needs no cooling water.", "m**2", "A_o"),
        ),
        formulas=(
            "t_o = t_a + (P_f + P_c)/(α·A)",
            "P_a = α·A·(t_z − t_a), P_w = P_f + P_c − P_a",
            "q_w = P_w/(ρ·c·Δt), A_o = (P_f + P_c)/[α·(t_z − t_a)]",
        ),
        assumptions=(
            "The housing and the oil have one temperature.",
            "The heat transfer coefficient does not change with the temperature.",
            "Cooling water has 997 kg/m³ and 4180 J/(kg·K).",
        ),
        limitations=(
            "Bearing friction falls when the oil gets warmer: repeat it with the oil viscosity at the temperature found.",
            "The balls or rollers and the bearing rings run hotter than the housing.",
            "Sun, a hot neighbour or a guard that stops the air raise the temperature.",
        ),
        sources=(HOUSING_HEAT,),
        related=(
            "mechanical/M-3201",
            "mechanical/Q-3302",
            "mechanical/Q-3304",
        ),
        formula=_formula,
    )
)
