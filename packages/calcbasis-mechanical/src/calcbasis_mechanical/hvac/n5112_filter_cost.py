"""mechanical/N-5112 — cost of air filters over their life."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-5112"


def _formula(v, ctx):
    clean, dirty, life, n = v["initial_loss"], v["final_loss"], v["service_time"], v["exponent"]
    if dirty < clean:
        raise scope_error(CALC_ID, "the filter loses less pressure when dirty.", "final_loss must exceed initial_loss.")
    rise = dirty - clean
    per_pascal = v["air_flow"] / (3.6e6 * v["fan_efficiency"])  # kW per Pa

    def yearly(hours: float, end: float) -> tuple[float, float, float, float]:
        mean = clean + (end - clean) / (n + 1.0)
        energy = per_pascal * mean * v["yearly_hours"]
        return mean, energy, energy * v["energy_price"], v["change_cost"] * v["yearly_hours"] / hours

    mean, energy, power_cost, change_cost = yearly(life, dirty)
    out = {
        "mean_loss": mean,
        "yearly_energy": energy,
        "yearly_energy_cost": power_cost,
        "yearly_change_cost": change_cost,
        "yearly_cost": power_cost + change_cost,
    }
    slope = v["energy_price"] * per_pascal * rise * n
    if slope > 0.0 and v["change_cost"] > 0.0:
        factor = (v["change_cost"] * (n + 1.0) / (slope * life)) ** (1.0 / (n + 1.0))
        if 0.01 <= factor <= 100.0:
            best = clean + rise * factor**n
            parts = yearly(life * factor, best)
            out["best_time"], out["best_final_loss"] = life * factor, best
            out["best_yearly_cost"] = parts[2] + parts[3]
            if factor > 1.5:
                ctx.warn(
                    "beyond_the_data", "The best time is far beyond your time of service. Check the limit of the maker."
                )
        else:
            ctx.warn("no_best_time", "The best time is far away from your time of service and is left out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air filter: mean pressure loss, energy, cost per year and best time to change",
        version="1.0.0",
        summary=(
            "Mean pressure loss of an air filter that clogs, the electricity of the fan for it, the cost per year "
            "of energy and filters, and the running time and final pressure loss at which this cost is least."
        ),
        keywords=(
            "air filter life cycle cost",
            "filter change interval",
            "final pressure drop",
            "average pressure drop filter",
            "filter energy consumption",
            "optimum final resistance",
            "过滤器寿命周期费用",
            "过滤器终阻力",
            "平均阻力",
            "更换周期",
            "过滤器能耗",
        ),
        inputs=(
            Param(
                "air_flow",
                "Air flow through the filter.",
                unit="m**3/h",
                symbol="V_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_loss",
                "Pressure loss of the clean filter.",
                unit="Pa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_loss",
                "Pressure loss when the filter is changed.",
                unit="Pa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "service_time",
                "Running time between two changes.",
                unit="h",
                symbol="t_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exponent",
                "Exponent of the rise of the pressure loss over time: 1 for a straight line, more if it rises faster in the end.",
                symbol="n_e",
                hard_min=0.2,
                hard_max=6.0,
                default=1.0,
                default_reason="straight line",
            ),
            Param(
                "fan_efficiency",
                "Efficiency of fan, drive and motor together.",
                symbol="η_f",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "yearly_hours",
                "Running time per year.",
                unit="h",
                symbol="h_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
                default=8760.0,
                default_reason="runs all year",
            ),
            Param(
                "energy_price",
                "Price of electricity per kWh, in any currency, the same everywhere.",
                unit="1/(kW*h)",
                symbol="k_e",
                hard_min=0.0,
            ),
            Param(
                "change_cost",
                "Filter, labour and disposal for one change, in any currency, the same everywhere.",
                symbol="C_f",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("mean_loss", "Mean pressure loss.", "Pa", "p_m"),
            Output("yearly_energy", "Electricity of the fan for the filter per year.", "kW*h", "E_y"),
            Output("yearly_energy_cost", "Cost of this electricity per year.", "1", "C_e"),
            Output("yearly_change_cost", "Cost of the changes per year.", "1", "C_c"),
            Output("yearly_cost", "Total cost per year.", "1", "C_y"),
            Output("best_time", "Running time with the least cost.", "h", "t_b"),
            Output("best_final_loss", "Pressure loss at that time.", "Pa", "p_b"),
            Output("best_yearly_cost", "Cost per year with that time.", "1", "C_b"),
        ),
        formulas=(
            "p(t) = p_1 + (p_2 − p_1)·(t/t_f)^n_e",
            "p_m = p_1 + (p_2 − p_1)/(n_e + 1)",
            "E_y = V_a·p_m·h_y/(3.6·10⁶·η_f)",
            "C_e = E_y·k_e, C_c = C_f·h_y/t_f, C_y = C_e + C_c",
            "t_b = t_f·{C_f·(n_e + 1)·3.6·10⁶·η_f/[k_e·V_a·(p_2 − p_1)·n_e·t_f]}^[1/(n_e + 1)]",
            "p_b = p(t_b)",
            "C_b = C_y(t_b)",
        ),
        assumptions=(
            "The fan keeps the air flow constant, by its speed or by a damper that opens as the filter clogs.",
            "The dust load is the same all the time.",
            "Prices do not change and money has no interest.",
        ),
        limitations=(
            "Never go above the final pressure loss that the maker allows, whatever the best time says.",
            (
                "Hygiene asks for a change after a given time, often one year for the first filter stage, even if the "
                "cost says later."
            ),
            "Without control the air flow falls as the filter clogs, and the energy differs.",
        ),
        sources=(
            own(
                "Energy of the fan and least cost per time",
                "Fan power is flow times pressure loss over efficiency; the mean over the time of service and the derivative of the cost per hour give the results.",
            ),
        ),
        related=(
            "mechanical/N-5110",
            "mechanical/N-5114",
            "mechanical/N-5211",
        ),
        formula=_formula,
    )
)
