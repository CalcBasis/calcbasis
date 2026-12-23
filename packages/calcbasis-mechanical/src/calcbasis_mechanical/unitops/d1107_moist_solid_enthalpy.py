"""mechanical/D-1107 — specific heat and heat content of a moist solid."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOIST_SOLID, ROTARY_DRYER, WATER_HEAT, positive

CALC_ID = "mechanical/D-1107"


def _formula(v, ctx):
    x, t1 = v["moisture"], v["temperature"]
    dry = v["solid_specific_heat"] / 1000.0 + x * WATER_HEAT
    out = {
        "specific_heat_dry_basis": dry,
        "specific_heat_wet_basis": dry / (1.0 + x),
        "enthalpy": dry * t1,
        "enthalpy_per_moist_mass": dry * t1 / (1.0 + x),
    }
    if v["end_temperature"] is not None:
        out["heat_per_dry_mass"] = dry * (v["end_temperature"] - t1)
        if v["dry_solid_flow"] is not None:
            out["heat_flow"] = v["dry_solid_flow"] * out["heat_per_dry_mass"] / 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific heat and enthalpy of a moist solid",
        version="1.0.0",
        summary=(
            "Specific heat and heat content of a wet material from its dry solid and its water, and the heat that "
            "warms it to another temperature."
        ),
        keywords=(
            "wet solid specific heat",
            "moist material enthalpy",
            "heat to warm wet feed",
            "mixing rule heat capacity",
            "湿物料比热",
            "湿物料焓",
            "物料升温热量",
            "湿料热容",
        ),
        inputs=(
            positive("solid_specific_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            Param("moisture", "Moisture, kg of water per kg of dry solid.", unit="1", symbol="X", hard_min=0.0),
            Param(
                "temperature", "Temperature of the material.", unit="degC", symbol="t_1", hard_min=0.0, hard_max=300.0
            ),
            Param(
                "end_temperature",
                "Temperature after warming or cooling.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=300.0,
                required=False,
            ),
            positive("dry_solid_flow", "Flow of dry solid, for the heat flow.", "kg/h", "L_s", required=False),
        ),
        outputs=(
            Output("specific_heat_dry_basis", "Specific heat per kg of dry solid.", "kJ/(kg*K)", "c_d"),
            Output("specific_heat_wet_basis", "Specific heat per kg of moist material.", "kJ/(kg*K)", "c_m"),
            Output("enthalpy", "Heat content per kg of dry solid, from 0 °C.", "kJ/kg", "h_1"),
            Output("enthalpy_per_moist_mass", "Heat content per kg of moist material.", "kJ/kg", "h_m"),
            Output("heat_per_dry_mass", "Heat for the change of temperature, per kg of dry solid.", "kJ/kg", "q_s"),
            Output("heat_flow", "Heat flow for this change.", "kW", "Q_s"),
        ),
        formulas=(
            "c_d = c_s/1000 + 4.186·X, c_m = c_d/(1 + X)",
            "h_1 = c_d·t_1, h_m = h_1/(1 + X)",
            "q_s = c_d·(t_2 − t_1), Q_s = L_s·q_s/3600",
        ),
        assumptions=(
            ("The specific heats are constant and add up by mass."),
            ("No water evaporates and none freezes while the material warms."),
        ),
        limitations=(
            ("The heat that binds the last water is not counted; see mechanical/D-1106."),
            ("Dry solids take up more heat when they are hot; use the mean specific heat over the range."),
        ),
        sources=(
            MOIST_SOLID,
            ROTARY_DRYER,
        ),
        related=(
            "mechanical/D-1101",
            "mechanical/D-1106",
            "mechanical/D-4101",
            "mechanical/D-4203",
        ),
        formula=_formula,
    )
)
