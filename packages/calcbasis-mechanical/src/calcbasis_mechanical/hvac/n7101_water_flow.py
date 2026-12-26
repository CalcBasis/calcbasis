"""mechanical/N-7101 — water flow of a load."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_WATER

CALC_ID = "mechanical/N-7101"


def _formula(v, ctx):
    units = v["units"]
    total = sum(u["number"] * u["load"] / (1.163 * u["temperature_difference"]) for u in units)
    load = sum(u["number"] * u["load"] for u in units)
    flow = total if v["pump_flow"] is None else min(total, v["pump_flow"])
    if flow < 0.5 * total:
        ctx.warn("small_pump", "The pumps give less than half of what the units ask for.")
    return {
        "flow": flow,
        "mass_flow": flow / 3.6,
        "sum_flow": total,
        "load": load,
        "mean_difference": load / (1.163 * total),
        "diversity": flow / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chilled and heating water flow of a pipe section",
        version="1.0.0",
        summary=(
            "Water flow of a pipe that serves several units, from their loads and temperature differences, "
            "limited to the flow of the pump, with the mean temperature difference."
        ),
        keywords=(
            "chilled water flow",
            "heating water flow",
            "temperature difference",
            "pipe section flow",
            "fan coil water flow",
            "water flow of a load",
            "空调水流量",
            "供暖水流量",
            "冷冻水流量",
            "热水流量",
            "供回水温差",
        ),
        inputs=(
            Param(
                "units",
                "Units that the pipe serves, one row for each kind.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("number", "Number of these units.", symbol="n_j", hard_min=1.0, hard_max=1000.0, whole=True),
                    Param(
                        "load",
                        "Cooling or heating load of one unit.",
                        unit="kW",
                        symbol="Q_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "temperature_difference",
                        "Difference of supply and return water.",
                        unit="delta_degC",
                        symbol="Δt_j",
                        hard_min=0.5,
                        hard_max=80.0,
                    ),
                ),
            ),
            Param(
                "pump_flow",
                "Flow of the pumps, which the sum cannot exceed.",
                unit="m**3/h",
                symbol="G_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("flow", "Water flow of the pipe.", "m**3/h", "G"),
            Output("mass_flow", "Mass flow.", "kg/s", "M"),
            Output("sum_flow", "Sum of the flows of the units.", "m**3/h", "G_s"),
            Output("load", "Sum of the loads.", "kW", "Q"),
            Output("mean_difference", "Temperature difference of the mixed return water.", "delta_degC", "Δt"),
            Output("diversity", "Flow of the pipe over the sum.", "1", "k_G"),
        ),
        formulas=(
            "G_s = Σ n_j·Q_j/(1.163·Δt_j)",
            "G = min(G_s, G_p)",
            "Q = Σ n_j·Q_j",
            "Δt = Q/(1.163·G_s)",
            "M = G/3.6",
            "k_G = G/G_s",
        ),
        assumptions=(
            "Water has 1000 kg/m³ and 4.187 kJ/(kg·K).",
            "Each unit gets its design flow.",
        ),
        limitations=(
            "The measures cut the sum at the flow of the pumps: the units do not all need their flow at once.",
            (
                "GB 50736 advises at least 5 K for chilled water, 15 K for hot water in cold regions and 10 K where "
                "the winter is mild."
            ),
            "Hot water above 80 °C is 3 % lighter, so its volume flow is that much larger.",
        ),
        sources=(MEASURES_WATER,),
        related=(
            "mechanical/N-7102",
            "mechanical/N-7106",
            "mechanical/Q-5201",
        ),
        formula=_formula,
    )
)
