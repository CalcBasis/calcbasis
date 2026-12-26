"""mechanical/N-8204 — winter output of air source heat pumps."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_COLD, missing, scope_error

CALC_ID = "mechanical/N-8204"


def _formula(v, ctx):
    kind = v["defrosting"]
    if (kind == "factor") != (v["defrost_factor"] is not None):
        raise missing(CALC_ID, "defrosting = factor and defrost_factor belong together.", "Give both or neither.")
    factor = {"none": 1.0, "once_per_hour": 0.9, "twice_per_hour": 0.8}.get(kind, v["defrost_factor"])
    capacity = v["rated_capacity"] * v["temperature_factor"] * factor
    required = 2.0 if v["unit_kind"] == "water" else 1.8
    out = {"capacity": capacity, "defrost_factor": factor, "required_cop": required}
    if v["heat_load"] is not None:
        units = max(1, math.ceil(v["heat_load"] / capacity - 1e-9))
        if units > 1000:
            raise scope_error(CALC_ID, f"{units} units would be needed.", "Check the units of the capacities.")
        out["units"] = units
        out["total_capacity"] = units * capacity
        out["reserve"] = units * capacity / v["heat_load"]
    if v["power"] is not None:
        cop = capacity / v["power"]
        if cop > 12.0:
            raise scope_error(CALC_ID, f"a coefficient of performance of {cop:.3g} is not possible.", "Check power.")
        out["cop"] = cop
        if cop < required:
            ctx.warn(
                "cop_below_limit", f"The coefficient of performance is below {required:.2f}, the limit of the code."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air source heat pump: heating capacity in winter (GB 50736)",
        version="1.0.0",
        summary=(
            "Heating capacity of an air source heat pump at the outdoor design temperature, corrected for "
            "temperature and defrosting after GB 50736, with the number of units and the coefficient of "
            "performance that the code asks for."
        ),
        keywords=(
            "air source heat pump",
            "defrost correction",
            "heating capacity in winter",
            "winter design temperature",
            "heat pump derating",
            "空气源热泵",
            "融霜修正系数",
            "温度修正系数",
            "有效制热量",
            "冬季设计工况",
            "热泵台数",
        ),
        inputs=(
            Param(
                "rated_capacity",
                "Heating capacity of one unit at 7 °C dry bulb and 6 °C wet bulb.",
                unit="kW",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_factor",
                "Capacity at the outdoor design temperature over the rated one, from the data of the maker.",
                symbol="k_1",
                hard_min=0.1,
                hard_max=1.5,
            ),
            Param(
                "defrosting",
                "Defrosting in winter: none, once per hour, twice per hour, or a factor of the maker.",
                kind="choice",
                choices=("none", "once_per_hour", "twice_per_hour", "factor"),
                default="once_per_hour",
                default_reason="one defrost per hour",
            ),
            Param(
                "defrost_factor",
                "Factor of the maker for defrosting.",
                symbol="k_d",
                hard_min=0.3,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "heat_load",
                "Heat load at the outdoor design temperature.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "power",
                "Electric power of one unit at the outdoor design temperature.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "unit_kind",
                "water: the unit heats water. direct: it heats the air of the rooms.",
                kind="choice",
                choices=("water", "direct"),
                default="water",
                default_reason="unit that heats water",
            ),
        ),
        outputs=(
            Output("capacity", "Heating capacity of one unit at the design temperature.", "kW", "Q"),
            Output("defrost_factor", "Factor for defrosting.", "1", "k_2"),
            Output("units", "Units needed.", "1", "n"),
            Output("total_capacity", "Capacity of these units.", "kW", "Q_n"),
            Output("reserve", "Capacity over the heat load.", "1", "s"),
            Output("cop", "Coefficient of performance at the design temperature.", "1", "COP"),
            Output("required_cop", "Least coefficient of performance of the code.", "1", "COP_r"),
        ),
        formulas=(
            "Q = q·k_1·k_2",
            "k_2 = 1.0 (none), 0.9 (one defrost per hour), 0.8 (two), or k_d",
            "n = Q_h/Q, rounded up",
            "Q_n = n·Q",
            "s = Q_n/Q_h",
            "COP = Q/P",
            "COP_r = 2.00 (water), 1.80 (direct)",
        ),
        assumptions=(
            "The temperature factor is for the water or room temperature of the design.",
            "All units are equal.",
        ),
        limitations=(
            ("Defrosting takes most heat at 0 to 5 °C in humid air, not in the coldest hour. Check that range too."),
            "The code allows at most 20 % of the running time for defrosting.",
            (
                "The code advises other heat sources where the coefficient of performance at the design temperature "
                "is below the limit."
            ),
            "For the temperature at which the units just meet the load use mechanical/N-8205.",
        ),
        sources=(GB_50736_COLD,),
        related=(
            "mechanical/N-8205",
            "mechanical/N-8002",
            "mechanical/N-7204",
        ),
        formula=_formula,
    )
)
