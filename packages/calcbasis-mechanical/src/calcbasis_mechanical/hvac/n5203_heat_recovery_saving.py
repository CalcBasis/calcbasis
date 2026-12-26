"""mechanical/N-5203 — net saving of ventilation heat recovery."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-5203"


def _formula(v, ctx):
    mass = v["air_flow"] * v["air_density"] / 3600.0  # kg/s
    heat = mass * 1.01 * v["winter_efficiency"] * v["winter_degree_hours"]
    cold = mass * v["summer_efficiency"] * v["summer_enthalpy_hours"]
    if heat + cold <= 0.0:
        raise scope_error(CALC_ID, "nothing is recovered.", "Give degree hours and an efficiency above 0.")
    extra = v["air_flow"] * (v["supply_loss"] + v["exhaust_loss"]) / (3.6e6 * v["fan_efficiency"]) + v["drive_power"]
    used = extra * v["hours"]
    saved = heat / v["heating_cop"] + cold / v["cooling_cop"]
    net = saved - used
    out = {
        "heat_recovered": heat,
        "cold_recovered": cold,
        "electricity_used": used,
        "electricity_saved": saved,
        "net_saving": net,
        "extra_power": extra,
    }
    if used > 1e-9 * (heat + cold):
        out["seasonal_ratio"] = (heat + cold) / used
    if v["winter_efficiency"] > 1e-6:
        out["break_even_difference"] = extra * v["heating_cop"] / (mass * 1.01 * v["winter_efficiency"])
    if net <= 0.0:
        ctx.warn("no_saving", "Fans and drive need more electricity than the recovery saves.")
    if v["energy_price"] is not None:
        out["yearly_saving"] = net * v["energy_price"]
        if v["investment"] is not None and out["yearly_saving"] > 1e-9 * max(v["investment"], 1.0):
            out["payback"] = v["investment"] / out["yearly_saving"]
    elif v["investment"] is not None:
        raise missing(CALC_ID, "the payback needs a price.", "Give energy_price.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery of ventilation: net energy saved over a year",
        version="1.0.0",
        summary=(
            "Heat and cold that a heat exchanger or wheel recovers from the exhaust air over a year, the "
            "electricity that its pressure loss and drive cost, the net saving in electricity and money, and the "
            "outdoor temperature from which it pays."
        ),
        keywords=(
            "heat recovery net saving",
            "seasonal heat recovery",
            "degree hours ventilation",
            "fan energy of heat recovery",
            "energy wheel payback",
            "heat recovery coefficient of performance",
            "热回收节能量",
            "热回收装置能耗",
            "热回收回收期",
            "风机附加能耗",
            "净节能",
        ),
        inputs=(
            Param(
                "air_flow",
                "Air flow, the same on both sides.",
                unit="m**3/h",
                symbol="V_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "winter_efficiency", "Efficiency in winter: of temperature.", symbol="η_w", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "summer_efficiency",
                "Efficiency in summer: of enthalpy for wheels, of temperature for plates.",
                symbol="η_u",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "winter_degree_hours",
                "Sum over the heating hours of room less outdoor temperature, in K times hours.",
                unit="delta_degC*h",
                symbol="G_w",
                hard_min=0.0,
            ),
            Param(
                "summer_enthalpy_hours",
                "Sum over the cooling hours of outdoor less room enthalpy, in kJ/kg times hours.",
                unit="kJ*h/kg",
                symbol="G_u",
                hard_min=0.0,
                default=0.0,
                default_reason="no recovery in summer",
            ),
            Param(
                "hours",
                "Hours in which the air passes the exchanger.",
                unit="h",
                symbol="h_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            Param(
                "supply_loss",
                "Pressure loss on the supply side with its filter.",
                unit="Pa",
                symbol="Δp_1",
                hard_min=0.0,
            ),
            Param(
                "exhaust_loss",
                "Pressure loss on the exhaust side with its filter.",
                unit="Pa",
                symbol="Δp_2",
                hard_min=0.0,
            ),
            Param(
                "fan_efficiency",
                "Efficiency of fan, drive and motor together.",
                symbol="η_f",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "drive_power",
                "Power of the wheel or the pump.",
                unit="kW",
                symbol="P_d",
                hard_min=0.0,
                default=0.0,
                default_reason="no drive",
            ),
            Param(
                "heating_cop",
                "Heat per electricity of the heating that is saved.",
                symbol="COP_h",
                hard_min=0.1,
                hard_max=30.0,
                default=1.0,
                default_reason="electric heating",
            ),
            Param(
                "cooling_cop",
                "Cold per electricity of the cooling that is saved.",
                symbol="COP_c",
                hard_min=0.1,
                hard_max=30.0,
                default=3.0,
                default_reason="small cooling plant, an assumption",
            ),
            Param(
                "energy_price",
                "Price of electricity per kWh, in any currency, the same everywhere.",
                unit="1/(kW*h)",
                symbol="k_e",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "investment",
                "Extra cost of the heat recovery, in any currency, the same everywhere.",
                symbol="C_i",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_recovered", "Heat recovered per year.", "kW*h", "Q_w"),
            Output("cold_recovered", "Cold recovered per year.", "kW*h", "Q_u"),
            Output("electricity_used", "Electricity of fans and drive per year.", "kW*h", "E_f"),
            Output("electricity_saved", "Electricity of heating and cooling saved per year.", "kW*h", "E_s"),
            Output("net_saving", "Net electricity saved per year.", "kW*h", "E_n"),
            Output("seasonal_ratio", "Heat and cold recovered per electricity used.", "1", "r_e"),
            Output("extra_power", "Power of fans and drive for the exchanger.", "kW", "P_x"),
            Output(
                "break_even_difference", "Temperature difference from which it pays in winter.", "delta_degC", "Δt_b"
            ),
            Output("yearly_saving", "Money saved per year.", "1", "C_y"),
            Output("payback", "Simple payback time in years.", "1", "n_y"),
        ),
        formulas=(
            "Q_w = V_a·ρ_a·1.01·η_w·G_w/3600",
            "Q_u = V_a·ρ_a·η_u·G_u/3600",
            "P_x = V_a·(Δp_1 + Δp_2)/(3.6·10⁶·η_f) + P_d",
            "E_f = P_x·h_y",
            "E_s = Q_w/COP_h + Q_u/COP_c",
            "E_n = E_s − E_f",
            "r_e = (Q_w + Q_u)/E_f",
            "Δt_b = 3600·P_x·COP_h/(V_a·ρ_a·1.01·η_w)",
            "C_y = E_n·k_e, n_y = C_i/C_y",
        ),
        assumptions=(
            "Both air flows are equal and the efficiencies stay the same over the season.",
            "The heat of the fans is left out.",
        ),
        limitations=(
            (
                "In mild weather the exchanger should be bypassed. Count only the hours in which it runs, and the "
                "degree hours of these hours."
            ),
            "Frost protection lowers the heat recovered in cold places.",
            "For degree hours from monthly means see mechanical/N-1007: degree days times 24.",
            (
                "Heat from gas or district heating has another price than electricity. Take the ratio of the prices "
                "as heating_cop."
            ),
        ),
        sources=(
            own(
                "Sum of the heat over the year",
                "The heat recovered is flow, efficiency and temperature difference summed over the hours; the fans need flow times pressure loss over efficiency.",
            ),
        ),
        related=(
            "mechanical/N-5202",
            "mechanical/N-5201",
            "mechanical/N-1007",
        ),
        formula=_formula,
    )
)
