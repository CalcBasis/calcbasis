"""mechanical/N-6104 — supply air temperature difference and flow."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_AIR, missing
from ._smoke import AIR

CALC_ID = "mechanical/N-6104"


PROCESS = {
    "process_above_1": (None, 15.0),
    "process_1": (6.0, 9.0),
    "process_0_5": (3.0, 6.0),
    "process_0_2": (2.0, 3.0),
}


def _formula(v, ctx):
    if v["purpose"] == "comfort":
        if v["outlet_height"] is None:
            raise missing(CALC_ID, "the height of the outlets is missing.", "Give outlet_height for comfort.")
        low, high = (5.0, 10.0) if v["outlet_height"] <= 5.0 else (10.0, 15.0)
    else:
        low, high = PROCESS[v["purpose"]]
    used = high if v["temperature_difference"] is None else v["temperature_difference"]
    if used > high + 1e-9:
        ctx.warn("large_difference", f"Clause 7.4.10 recommends no more than {high:g} °C here.")
    elif low is not None and used < low - 1e-9:
        ctx.warn("small_difference", f"Below {low:g} °C the system moves more air than it has to.")
    flow = 3600.0 * v["sensible_load"] / (v["air_density"] * 1.01 * used)
    out = {
        "flow": flow,
        "supply_temperature": v["room_temperature"] - used,
        "difference": used,
        "largest_difference": high,
    }
    if low is not None:
        out["least_difference"] = low
    if v["volume"] is not None:
        out["air_changes"] = flow / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Supply air temperature difference and air flow of an air conditioned room (GB 50736)",
        version="1.0.0",
        summary=(
            "Supply air for the sensible cooling load of a room with outlets above, with the temperature "
            "difference that clause 7.4.10 of GB 50736 recommends for comfort or for a process, and the air "
            "changes that follow."
        ),
        keywords=(
            "supply air temperature difference",
            "supply air flow",
            "sensible cooling load",
            "air changes",
            "comfort air conditioning",
            "process air conditioning",
            "送风温差",
            "送风量",
            "换气次数",
            "舒适性空调",
            "工艺性空调",
            "室温允许波动范围",
        ),
        inputs=(
            Param(
                "purpose",
                "Purpose: comfort, or a process with the allowed swing of the room temperature (above ±1 °C, ±1, ±0.5, or ±0.1 to 0.2 °C).",
                kind="choice",
                choices=("comfort", "process_above_1", "process_1", "process_0_5", "process_0_2"),
                default="comfort",
                default_reason="rooms for people",
            ),
            Param(
                "sensible_load",
                "Sensible cooling load of the room.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_temperature", "Temperature of the room.", unit="degC", symbol="t_n", hard_min=5.0, hard_max=40.0
            ),
            Param(
                "outlet_height",
                "Height of the outlets above the floor, for comfort.",
                unit="m",
                symbol="h_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "temperature_difference",
                "Room above supply air; the largest recommended value if left out.",
                unit="delta_degC",
                symbol="Δt_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the room.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("flow", "Supply air.", "m**3/h", "V"),
            Output("supply_temperature", "Temperature of the supply air.", "degC", "t_s"),
            Output("difference", "Temperature difference used.", "delta_degC", "Δt_s"),
            Output("least_difference", "Lower end of the recommended range.", "delta_degC", "Δt_min"),
            Output("largest_difference", "Upper end of the recommended range.", "delta_degC", "Δt_max"),
            Output("air_changes", "Air changes per hour.", "1/h", "N"),
        ),
        formulas=(
            "Δt_min and Δt_max from clause 7.4.10",
            "Δt_s = Δt_g, or Δt_max",
            "V = 3600·Q_s/(ρ·c_p·Δt_s), c_p = 1.01 kJ/(kg·K)",
            "t_s = t_n − Δt_s",
            "N = V/V_r",
        ),
        assumptions=(
            "Cooling with outlets above the occupied zone and mixed air.",
            "The air also has to carry the moisture: see mechanical/N-5001 for the full state of the supply air.",
        ),
        limitations=(
            (
                "For comfort: 5 to 10 °C up to a height of 5 m, 10 to 15 °C above. For a process: up to 15 °C, 6 to 9 "
                "°C, 3 to 6 °C and 2 to 3 °C."
            ),
            (
                "Displacement and underfloor supply need smaller differences: see mechanical/N-6107 and "
                "mechanical/N-6108."
            ),
            "Supply air below the dew point of the room makes the outlets drip.",
        ),
        sources=(GB_50736_AIR,),
        related=(
            "mechanical/N-5001",
            "mechanical/N-6004",
            "mechanical/N-6005",
        ),
        formula=_formula,
    )
)
