"""mechanical/Q-5202 — primary and secondary pumping: flow in the bypass and temperatures."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE

CALC_ID = "mechanical/Q-5202"


def _formula(v, ctx):
    primary, secondary = v["machines"] * v["primary_flow"], v["secondary_flow"]
    cold, back = v["machine_outlet_temperature"], v["load_return_temperature"]
    if cold == back:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: supply and return have one temperature.", hint="No heat is moved then."
        )
    bypass = primary - secondary
    if bypass >= 0.0:
        to_load, to_machine = cold, (secondary * back + bypass * cold) / primary
    else:
        to_load, to_machine = (primary * cold - bypass * back) / secondary, back
        ctx.warn(
            "reverse_flow",
            "The secondary loop takes more than the primary pumps give: return water mixes into the supply. "
            "Start another machine or raise the temperature difference at the load.",
        )
    duty = v["density"] * v["specific_heat"] * primary / 3600.0 * abs(to_machine - cold)
    out = {
        "bypass_flow": bypass,
        "supply_temperature": to_load,
        "machine_inlet_temperature": to_machine,
        "duty": duty,
        "duty_per_machine": duty / v["machines"],
        "machines_for_flow": float(math.ceil(secondary / v["primary_flow"] - 1e-9)),
    }
    if v["machine_duty"] is not None:
        out["load_factor"] = out["duty_per_machine"] / v["machine_duty"]
        out["machines_for_duty"] = float(max(1, math.ceil(duty / v["machine_duty"] - 1e-9)))
        if out["load_factor"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The machines cannot hold their outlet temperature at this duty.")
        elif out["machines_for_flow"] > out["machines_for_duty"]:
            ctx.warn(
                "low_temperature_difference",
                "The flow calls for more machines than the heat does: the temperature difference at the load is too small.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Primary and secondary pumping: flow in the bypass and temperatures",
        version="1.0.0",
        summary="Flow and direction in the common pipe of a primary and secondary pumping loop, the temperatures that reach the load and the chillers or boilers, the duty, and the number of machines that covers the secondary flow.",
        keywords=(
            "primary secondary pumping",
            "decoupler",
            "common pipe",
            "low delta T",
            "chilled water plant",
            "一次泵二次泵",
            "二级泵系统",
            "平衡管",
            "盈亏管",
            "小温差大流量",
        ),
        inputs=(
            Param(
                "primary_flow",
                "Flow of one primary pump with its machine.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("machines", "Machines in service.", symbol="z", hard_min=1.0, whole=True, hard_max=50.0),
            Param(
                "secondary_flow",
                "Flow of the secondary loop.",
                unit="m**3/h",
                symbol="Q_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machine_outlet_temperature",
                "Temperature behind the machines.",
                unit="degC",
                symbol="t_s",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "load_return_temperature",
                "Temperature that comes back from the load.",
                unit="degC",
                symbol="t_r",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat.",
                unit="kJ/(kg*K)",
                symbol="c",
                required=False,
                default=4.19,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machine_duty",
                "Capacity of one machine.",
                unit="kW",
                symbol="P_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bypass_flow", "Flow in the common pipe, positive from supply to return.", "m**3/h", "Q_b"),
            Output("supply_temperature", "Temperature that reaches the load.", "degC", "t_2"),
            Output("machine_inlet_temperature", "Temperature before the machines.", "degC", "t_1"),
            Output("duty", "Heat moved between load and machines.", "kW", "P"),
            Output("duty_per_machine", "Duty of each machine.", "kW", "P_z"),
            Output("load_factor", "Duty of a machine over its capacity.", "1", "y"),
            Output("machines_for_flow", "Least machines whose primary flow covers the secondary flow.", "1", "z_Q"),
            Output("machines_for_duty", "Least machines whose capacity covers the duty.", "1", "z_P"),
        ),
        formulas=(
            "Q_b = z·Q_1 − Q_2",
            "Q_b ≥ 0: t_2 = t_s, t_1 = (Q_2·t_r + Q_b·t_s)/(z·Q_1)",
            "Q_b < 0: t_1 = t_r, t_2 = (z·Q_1·t_s − Q_b·t_r)/Q_2",
            "P = ρ·c·z·Q_1·|t_1 − t_s|",
        ),
        assumptions=(
            "The streams mix fully at the ends of the common pipe.",
            "All machines have the same flow and the same outlet temperature.",
            "The common pipe is so short and wide that neither loop drives the other.",
        ),
        limitations=("Storage, heat gain of pipes and heat of the pumps are not counted.",),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-5201",
            "mechanical/Q-1101",
            "mechanical/P-342",
        ),
        formula=_formula,
    )
)
