"""mechanical/C-9507 — Concrete pumps and mixer trucks for a pour (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, not_negative, positive
from ._mass import SCOPE

CALC_ID = "mechanical/C-9507"


def _formula(v, ctx):
    output = v["largest_output"] * v["pipe_factor"] * v["efficiency"]
    hours = v["round_trip"] / v["truck_speed"] + v["stop_time"]
    exact = output / v["truck_volume"] * hours
    if exact <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a truck needs some time for its trip.", hint="Give round_trip or stop_time."
        )
    trucks = math.ceil(exact * (1.0 - 1e-9))
    pumps = v["pumps"]
    result = {
        "pump_output": output,
        "trucks_per_pump": float(trucks),
        "exact_trucks": exact,
        "all_trucks": float(math.ceil(exact * pumps * (1.0 - 1e-9))),
        "site_output": output * pumps,
        "time_per_truck": 60.0 * v["truck_volume"] / output,
        "trip_time": hours,
    }
    if v["volume"] is not None:
        result["pour_time"] = v["volume"] / result["site_output"]
        result["truck_loads"] = float(math.ceil(v["volume"] / v["truck_volume"] * (1.0 - 1e-9)))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete pumps and mixer trucks for a pour (GB 50496)",
        version="1.0.0",
        summary="Real output of a concrete pump, mixer trucks that keep it running, and the time of a pour, to GB 50496-2018, Appendix A.",
        keywords=(
            "concrete pump",
            "mixer truck",
            "pour time",
            "pump output",
            "mass concrete",
            "concrete delivery",
            "混凝土泵",
            "搅拌运输车",
            "搅拌车数量",
            "泵送量",
            "浇筑时间",
            "大体积混凝土",
            "作业效率",
            "GB 50496",
        ),
        inputs=(
            positive("largest_output", "Largest output of the pump by its maker.", "m**3/hour", "Q_m"),
            Param(
                "pipe_factor",
                "Factor for the pipes, 0.8 to 0.9.",
                unit="1",
                symbol="α_1",
                default=0.8,
                default_reason="the lower value of the standard",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "efficiency",
                "Share of the time in which the pump works, 0.5 to 0.7.",
                unit="1",
                symbol="η_w",
                default=0.5,
                default_reason="the lower value of the standard",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive("truck_volume", "Concrete in one truck.", "m**3", "V"),
            not_negative("round_trip", "Way of the truck to the site and back.", "km", "L"),
            positive("truck_speed", "Mean speed of the truck.", "km/hour", "S"),
            not_negative(
                "stop_time",
                "Time in which the truck stands on one trip, for loading, waiting, unloading and washing.",
                "hour",
                "T_t",
            ),
            Param(
                "pumps",
                "Number of pumps.",
                unit="1",
                symbol="n_p",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one pump",
            ),
            positive("volume", "Concrete of the pour, for its time.", "m**3", "V_c", False),
        ),
        outputs=(
            Output("pump_output", "Real mean output of one pump.", "m**3/hour", "Q_1"),
            Output("trucks_per_pump", "Trucks for one pump, rounded up.", "1", "N"),
            Output("exact_trucks", "The same before rounding.", "1", "N_1"),
            Output("all_trucks", "Trucks for all pumps together, rounded up once.", "1", "N_s"),
            Output("site_output", "Output of all pumps.", "m**3/hour", "Q_s"),
            Output("time_per_truck", "Time in which the pump empties one truck.", "minute", "t_v"),
            Output("trip_time", "Time of one full trip.", "hour", "t_r"),
            Output("pour_time", "Time of the whole pour.", "hour", "t_c"),
            Output("truck_loads", "Truck loads for the pour.", "1", "n_v"),
        ),
        formulas=(
            "Q_1 = Q_m·α_1·η_w",
            "t_r = L/S + T_t",
            "N_1 = Q_1/V·t_r, N = N_1 rounded up",
            "Q_s = n_p·Q_1, N_s = n_p·N_1 rounded up",
            "t_v = V/Q_1, t_c = V_c/Q_s",
        ),
        assumptions=(
            "The pumps work without a break and all trucks carry the same load.",
            "The low default factors give a longer pour but fewer trucks. Take the upper values when you order trucks.",
        ),
        limitations=(
            SCOPE,
            "The next layer must reach the concrete before the last one sets. Compare the time of a layer with the setting time of the mix.",
            "Traffic at the time of the pour decides the speed of the trucks. Keep a truck in reserve.",
        ),
        sources=(gb50496("A.0.1, A.0.2", "Output of a pump and the number of trucks."),),
        related=(
            "mechanical/C-9509",
            "mechanical/C-9501",
            "mechanical/C-9504",
        ),
        formula=_formula,
    )
)
