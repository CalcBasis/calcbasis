"""mechanical/Q-4207 — solar water pump: daily water and size of the array."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G, one_of

CALC_ID = "mechanical/Q-4207"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("daily_volume", "array_power"))
    # kWh to lift one cubic metre
    lift = v["density"] * G * v["head"] / 3.6e6
    per_peak = v["sun_energy"] * v["array_factor"]
    if given == "daily_volume":
        volume = v["daily_volume"]
        power = volume * lift / v["pump_set_efficiency"] / per_peak
    else:
        power = v["array_power"]
        volume = power * per_peak * v["pump_set_efficiency"] / lift
    out = {
        "required_array_power": power,
        "water_per_day": volume,
        "hydraulic_energy": volume * lift,
        "electrical_energy": power * per_peak,
        "peak_flow": power * v["array_factor"] * v["pump_set_efficiency"] / lift,
    }
    if v["module_efficiency"] is not None:
        out["module_area"] = power / v["module_efficiency"]
    if v["reserve_days"] is not None:
        out["tank_volume"] = v["reserve_days"] * volume
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solar water pump: daily water and size of the array",
        version="1.0.0",
        summary="Peak power of the solar array that pumps a wanted volume of water per day, or the water that a given array pumps, from the head, the sun of the site and the efficiency of the pump set, with module area and tank volume.",
        keywords=(
            "solar pump sizing",
            "photovoltaic water pumping",
            "daily water volume",
            "array peak power",
            "solar borehole pump",
            "太阳能水泵",
            "光伏水泵",
            "日扬水量",
            "光伏容量",
            "光伏提水",
        ),
        inputs=(
            Param(
                "daily_volume",
                "Water wanted per day. Give this or the array power.",
                unit="m**3",
                symbol="V_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "array_power",
                "Peak power of the array at 1 kW/m² of sun.",
                unit="kW",
                symbol="P_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Total head: lift from the water level in operation, with friction.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sun_energy",
                "Energy of the sun on the plane of the modules per day.",
                unit="kW*hour/m**2",
                symbol="E_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=15.0,
            ),
            Param(
                "pump_set_efficiency",
                "Efficiency of pump, motor and converter together, mean of the day.",
                symbol="η_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "array_factor",
                "Real over ideal energy of the array: heat, dust, wiring and matching.",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "module_efficiency",
                "Efficiency of the modules, to find their area.",
                symbol="η_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "reserve_days",
                "Days without sun that the tank must bridge.",
                symbol="n_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_array_power", "Peak power of the array, wanted or given.", "kW", "P_p"),
            Output("water_per_day", "Water pumped per day.", "m**3", "V_d"),
            Output("hydraulic_energy", "Energy given to the water per day.", "kW*hour", "E_h"),
            Output("electrical_energy", "Electricity that the array gives per day.", "kW*hour", "E_e"),
            Output("peak_flow", "Flow in full sun, with the mean efficiency of the day.", "m**3/h", "Q_p"),
            Output("module_area", "Area of the modules.", "m**2", "A_m"),
            Output("tank_volume", "Water for the days without sun.", "m**3", "V_t"),
        ),
        formulas=(
            "E_h = ρ·g·V_d·H, E_e = E_h/η_p",
            "P_p = E_e·G_0/(E_s·f_a), G_0 = 1 kW/m²",
            "Q_p = P_p·f_a·η_p/(ρ·g·H)",
            "A_m = P_p/(G_0·η_m), V_t = n_d·V_d",
        ),
        assumptions=(
            "Water is stored in a tank, not electricity in a battery.",
            "The pump follows the sun; the efficiencies are means over the energy of the day.",
        ),
        limitations=(
            "Use the sun of the worst month in which the water is needed.",
            "A borehole must be able to give the flow in full sun; the water level drops while pumping.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-1101",
            "mechanical/P-341",
        ),
        formula=_formula,
    )
)
