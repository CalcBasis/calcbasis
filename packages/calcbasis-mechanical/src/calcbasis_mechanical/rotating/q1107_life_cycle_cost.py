"""mechanical/Q-1107 — life cycle cost of a pump, fan or compressor set."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import PRESENT_VALUE, annuity, scope_error

CALC_ID = "mechanical/Q-1107"


def _formula(v, ctx):
    years = v["years"]
    first = v["electrical_power"] * v["hours"] * v["energy_price"]
    energy_factor = annuity(v["interest"], v["energy_escalation"], years)
    energy = first * energy_factor
    service = (v["maintenance"] + v["downtime"]) * annuity(v["interest"], v["cost_escalation"], years)
    total = v["purchase"] + energy + service + v["end_cost"] / (1.0 + v["interest"]) ** years
    if total <= 0.0:
        raise scope_error(CALC_ID, "the costs add up to nothing or less.", "Check the signs and the prices.")
    return {
        "life_cycle_cost": total,
        "energy_cost": energy,
        "service_cost": service,
        "energy_share": energy / total,
        "first_year_energy_cost": first,
        "value_per_kilowatt": v["hours"] * v["energy_price"] * energy_factor,
        "equivalent_annual_cost": total / annuity(v["interest"], 0.0, years),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Life cycle cost of a pump, fan or compressor set",
        version="1.0.0",
        summary="Present value of purchase, electricity, maintenance and downtime of a pump, fan or compressor over its service years, with the share of each and the power that one unit of money saves.",
        keywords=(
            "life cycle cost",
            "present value of energy",
            "total cost of ownership",
            "cost of electricity over life",
            "全寿命周期成本",
            "寿命周期费用",
            "电费现值",
            "总拥有成本",
        ),
        inputs=(
            Param(
                "purchase",
                "Purchase and installation, in any currency; use the same one everywhere.",
                symbol="C_0",
                hard_min=0.0,
            ),
            Param("electrical_power", "Mean power taken from the mains.", unit="kW", symbol="P_1", hard_min=0.0),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            Param("energy_price", "Price of one kilowatt hour in that currency.", symbol="c_e", hard_min=0.0),
            Param(
                "maintenance",
                "Maintenance and spare parts per year.",
                symbol="C_m",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "downtime",
                "Cost of lost production per year.",
                symbol="C_d",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "end_cost",
                "Cost at the end of life; negative if the set can be sold.",
                symbol="C_x",
                required=False,
                default=0.0,
                default_reason="not counted",
            ),
            Param("years", "Years of service.", symbol="n", hard_min=1.0, whole=True, hard_max=100.0),
            Param("interest", "Interest rate per year, as 0.06 for 6 %.", symbol="i", hard_min=0.0, hard_max=1.0),
            Param(
                "energy_escalation",
                "Yearly rise of the energy price.",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="constant price",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "cost_escalation",
                "Yearly rise of maintenance and downtime cost.",
                symbol="e_m",
                required=False,
                default=0.0,
                default_reason="constant cost",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("life_cycle_cost", "Present value of all costs.", "1", "LCC"),
            Output("energy_cost", "Present value of the electricity.", "1", "C_E"),
            Output("service_cost", "Present value of maintenance and downtime.", "1", "C_M"),
            Output("energy_share", "Electricity over the whole cost.", "1", "s_E"),
            Output("first_year_energy_cost", "Electricity of one year at the price of today.", "1", "C_e1"),
            Output("value_per_kilowatt", "Present value of one kilowatt less taken from the mains.", "1", "v_kW"),
            Output("equivalent_annual_cost", "Equal yearly payment with the same present value.", "1", "C_a"),
        ),
        formulas=(
            "C_e1 = P_1·t_a·c_e",
            "a(e) = Σ_{j=1..n} [(1 + e)/(1 + i)]^j",
            "C_E = C_e1·a(e), C_M = (C_m + C_d)·a(e_m)",
            "LCC = C_0 + C_E + C_M + C_x/(1 + i)^n, C_a = LCC/a(0)",
        ),
        assumptions=(
            "Costs of a year are paid at its end; the first year already carries one rise of the price.",
            "Power and hours stay the same over the years.",
        ),
        limitations=(
            "Taxes, subsidies and the drop of efficiency by wear are not included.",
            "For a load that changes over the year use the mean power over the running hours.",
        ),
        sources=(PRESENT_VALUE,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-1108",
            "mechanical/Q-9303",
        ),
        formula=_formula,
    )
)
