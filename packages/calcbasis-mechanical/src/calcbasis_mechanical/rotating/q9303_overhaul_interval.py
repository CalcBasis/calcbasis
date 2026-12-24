"""mechanical/Q-9303 — best time to overhaul a worn pump, fan or compressor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WEAR, scope_error

CALC_ID = "mechanical/Q-9303"


def _formula(v, ctx):
    extra = v["present_power"] - v["new_power"]
    if extra <= 0.0:
        raise scope_error(
            CALC_ID, "the power has not risen, so no loss by wear can be seen.", "Compare at the same flow and head."
        )
    hours = v["hours_run"]
    rate = v["energy_price"] * extra / hours
    best = math.sqrt(2.0 * v["overhaul_cost"] / rate)
    out = {
        "best_interval": best,
        "hours_left": best - hours,
        "extra_power": extra,
        "loss_now": rate * hours,
        "loss_so_far": 0.5 * rate * hours * hours,
        "least_cost_rate": math.sqrt(2.0 * v["overhaul_cost"] * rate),
        "power_at_overhaul": v["new_power"] + extra * best / hours,
    }
    if v["hours_per_year"] is not None:
        out["days_left"] = 365.25 * (best - hours) / v["hours_per_year"]
    if hours >= best:
        ctx.warn("overhaul_due", "The losses since the last overhaul already exceed its cost: overhaul now.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best time to overhaul a worn pump, fan or compressor",
        version="1.0.0",
        summary="Running hours after which an overhaul pays, from the extra power that wear has caused since the last one, the price of electricity and the cost of the overhaul, with the money lost so far.",
        keywords=(
            "overhaul interval",
            "pump wear cost",
            "economic time for maintenance",
            "efficiency loss wear",
            "predictive maintenance pump",
            "大修周期",
            "磨损",
            "经济检修",
            "性能下降",
            "能耗增加",
        ),
        inputs=(
            Param(
                "overhaul_cost",
                "Cost of one overhaul, in any currency.",
                symbol="C_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "new_power",
                "Power from the mains after the last overhaul, at the duty point.",
                unit="kW",
                symbol="P_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "present_power",
                "Power now at the same flow and head.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours_run",
                "Running hours since the last overhaul.",
                unit="hour",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "energy_price",
                "Price of one kilowatt hour in that currency.",
                symbol="c_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours_per_year",
                "Running hours per year, to give the time left in days.",
                unit="hour",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
        ),
        outputs=(
            Output("best_interval", "Running hours between overhauls with the least cost.", "hour", "t_opt"),
            Output("hours_left", "Running hours left until then; negative if it is past.", "hour", "t_l"),
            Output("days_left", "The same in days of the calendar.", "day", "d_l"),
            Output("extra_power", "Extra power by wear now.", "kW", "ΔP"),
            Output("loss_now", "Money lost per running hour now.", "1", "c_l"),
            Output("loss_so_far", "Money lost since the last overhaul.", "1", "C_l"),
            Output("least_cost_rate", "Overhauls and losses per running hour at the best interval.", "1", "c_min"),
            Output("power_at_overhaul", "Power at the best time of the overhaul.", "kW", "P_opt"),
        ),
        formulas=(
            "ΔP = P − P_0, a = c_e·ΔP/t",
            "c(T) = C_o/T + a·T/2, t_opt = √(2·C_o/a)",
            "c_min = √(2·C_o·a), C_l = a·t²/2",
            "P_opt = P_0 + ΔP·t_opt/t",
        ),
        assumptions=(
            "The extra power grows evenly with the running hours.",
            "An overhaul brings the power back to its value when new.",
        ),
        limitations=(
            "Only the energy counts. Safety, vibration and the risk of a breakdown can call for an earlier overhaul.",
            "When wear lowers the flow and not the power, first convert the readings to the same flow and head.",
        ),
        sources=(WEAR,),
        related=(
            "mechanical/Q-1102",
            "mechanical/Q-1107",
            "mechanical/Q-1108",
        ),
        formula=_formula,
    )
)
