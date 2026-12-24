"""mechanical/Q-5201 — closed water loop: pump head and pressurization."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import density, vapour_pressure
from ._common import AIR_CUSHION, ATMOSPHERE, ATMOSPHERIC_PRESSURE, BALANCE, WATER, G, scope_error

CALC_ID = "mechanical/Q-5201"


def _formula(v, ctx):
    cold, hot = v["fill_temperature"], v["largest_temperature"]
    if hot < cold:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest temperature is below the lowest.",
            hint="In a chilled water loop the highest temperature is that of the building when the plant is off.",
        )
    air = v["atmospheric_pressure"]
    if air is None:
        air = ATMOSPHERE
        ctx.default_used("atmospheric_pressure", ATMOSPHERE, "kPa", "standard atmosphere at sea level")
    rho_1, rho_2 = density(cold), density(hot)
    if rho_2 >= rho_1:
        expansion = 0.0
        ctx.warn(
            "no_expansion", "The water does not grow between these temperatures; the vessel only holds the reserve."
        )
    else:
        expansion = rho_1 / rho_2 - 1.0
    gas = rho_1 * G * v["static_height"] / 1000.0 + v["top_pressure"]
    if gas >= v["final_pressure"]:
        raise scope_error(
            CALC_ID,
            f"the vessel already needs {gas:.4g} kPa for the height and the pressure at the top.",
            "Raise the final pressure or place the vessel higher.",
        )
    boiling = vapour_pressure(hot) - air
    if v["top_pressure"] <= boiling:
        ctx.warn("may_boil", f"At the highest point the water boils below {boiling:.4g} kPa gauge; raise the pressure.")
    reserve = v["water_reserve"] * v["system_volume"]
    gain = expansion * v["system_volume"]
    vessel = (gain + reserve) * (v["final_pressure"] + air) / (v["final_pressure"] - gas)
    filled = (gas + air) * vessel / (vessel - reserve) - air if vessel > 0.0 else gas
    return {
        "pump_head": 1000.0 * v["loop_loss"] / (rho_2 * G),
        "shaft_power": v["flow"] / 3600.0 * v["loop_loss"] / v["pump_efficiency"],
        "gas_pressure": gas,
        "filling_pressure": filled,
        "expansion_volume": gain,
        "vessel_volume": vessel,
        "expansion_share": expansion,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Closed water loop: pump head and pressurization",
        version="1.0.0",
        summary="Head and power of the circulating pump of a closed heating or cooling loop, whose height does not count, with the filling pressure, the expansion of the water and the size of a diaphragm expansion vessel.",
        keywords=(
            "closed loop pump head",
            "circulating pump heating system",
            "expansion vessel sizing",
            "filling pressure heating",
            "chilled water loop pressure",
            "闭式循环",
            "循环泵扬程",
            "膨胀罐",
            "定压",
            "充水压力",
            "空调冷冻水",
        ),
        inputs=(
            Param("flow", "Flow in the loop.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "loop_loss",
                "Friction loss all around the loop.",
                unit="kPa",
                symbol="Δp_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_efficiency",
                "Efficiency of the pump.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "system_volume",
                "Water in the whole loop.",
                unit="L",
                symbol="V_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fill_temperature",
                "Lowest temperature of the water, usually when it is filled.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "largest_temperature",
                "Highest mean temperature of the water.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "static_height",
                "Height of the highest point above the expansion vessel.",
                unit="m",
                symbol="h",
                hard_min=0.0,
            ),
            Param(
                "top_pressure",
                "Least gauge pressure at the highest point.",
                unit="kPa",
                symbol="p_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_pressure",
                "Largest gauge pressure at the vessel, below the safety valve.",
                unit="kPa",
                symbol="p_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_reserve",
                "Water kept in the cold vessel, over the volume of the loop.",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="no reserve",
                hard_min=0.0,
                hard_max=1.0,
            ),
            ATMOSPHERIC_PRESSURE,
        ),
        outputs=(
            Output("pump_head", "Head of the pump.", "m", "H"),
            Output("shaft_power", "Shaft power of the pump.", "kW", "P"),
            Output("gas_pressure", "Gauge pressure of the gas in the vessel before filling.", "kPa", "p_0"),
            Output("filling_pressure", "Gauge pressure at the vessel after cold filling.", "kPa", "p_a"),
            Output("expansion_volume", "Volume that the water gains.", "L", "V_e"),
            Output("vessel_volume", "Least volume of the vessel.", "L", "V_n"),
            Output("expansion_share", "Gain of volume over the volume of the loop.", "1", "e"),
        ),
        formulas=(
            "H = Δp_f/(ρ·g), P = Q·Δp_f/η",
            "p_0 = ρ_1·g·h + p_t",
            "e = ρ_1/ρ_2 − 1, V_e = e·V_s",
            "V_n = (V_e + x_r·V_s)·(p_e + p_atm)/(p_e − p_0)",
            "p_a + p_atm = (p_0 + p_atm)·V_n/(V_n − x_r·V_s)",
        ),
        assumptions=(
            "The vessel sits at the inlet side of the pump, where the pressure does not change when the pump starts.",
            "The gas keeps its temperature, and the loop itself does not stretch.",
        ),
        limitations=(
            "Water without antifreeze; glycol grows more.",
            "Codes ask for more reserve and for safety valves; they are not checked here.",
        ),
        sources=(
            BALANCE,
            AIR_CUSHION,
            WATER,
        ),
        related=(
            "mechanical/Q-5203",
            "mechanical/P-122",
            "mechanical/P-320",
        ),
        formula=_formula,
    )
)
