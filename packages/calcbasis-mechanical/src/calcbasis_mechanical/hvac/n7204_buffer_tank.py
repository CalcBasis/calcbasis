"""mechanical/N-7204 — buffer tank of a chiller or heat pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error
from ._hydronic import HEAT

CALC_ID = "mechanical/N-7204"


def _formula(v, ctx):
    surplus = v["stage_capacity"] - v["load"]
    if surplus <= 1e-9 * v["stage_capacity"]:
        raise scope_error(CALC_ID, "the load is not below the lowest stage.", "The machine runs all the time.")
    needed = 60.0 * v["running_time"] * surplus / (HEAT * v["temperature_band"])
    out = {"needed_volume": needed, "buffer_volume": max(0.0, needed - v["system_volume"])}
    if v["tank_volume"] is not None:
        store = HEAT * (v["system_volume"] + v["tank_volume"]) * v["temperature_band"]
        out["actual_time"] = store / (60.0 * surplus)
        out["starts"] = 3600.0 * v["stage_capacity"] / (4.0 * store)
        if out["actual_time"] < v["running_time"] * (1.0 - 1e-9):
            ctx.warn("tank_too_small", "The machine would run for a shorter time than wanted.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buffer tank of a chiller or heat pump: volume for the shortest running time",
        version="1.0.0",
        summary=(
            "Water volume that keeps a chiller, heat pump or boiler running for a wanted time at its lowest stage "
            "and part load, the buffer tank beside the water of the system, and the number of starts per hour."
        ),
        keywords=(
            "buffer tank",
            "buffer vessel",
            "short cycling",
            "minimum running time",
            "compressor starts",
            "system water volume",
            "缓冲水箱",
            "蓄能水箱",
            "最短运行时间",
            "压缩机启停",
            "系统水容量",
        ),
        inputs=(
            Param(
                "stage_capacity",
                "Capacity of the lowest stage of the machine.",
                unit="kW",
                symbol="Q_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Load of the system while the machine runs.",
                unit="kW",
                symbol="Q_l",
                hard_min=0.0,
                default=0.0,
                default_reason="no load, the shortest running time",
            ),
            Param(
                "running_time",
                "Shortest running time wanted.",
                unit="min",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
                default=10.0,
                default_reason="common value; ask the maker of the compressor",
            ),
            Param(
                "temperature_band",
                "Change of the water temperature between start and stop.",
                unit="delta_degC",
                symbol="Δt_b",
                hard_min=0.5,
                hard_max=40.0,
            ),
            Param(
                "system_volume",
                "Water that always circulates in the system.",
                unit="m**3",
                symbol="V_s",
                hard_min=0.0,
                default=0.0,
                default_reason="no water counted",
            ),
            Param(
                "tank_volume",
                "Volume of the chosen tank.",
                unit="m**3",
                symbol="V_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("needed_volume", "Water volume needed.", "m**3", "V_n"),
            Output("buffer_volume", "Volume of the buffer tank needed.", "m**3", "V_b"),
            Output("actual_time", "Running time with the chosen tank.", "min", "τ_a"),
            Output("starts", "Most starts per hour with the chosen tank, at half of the stage.", "1/h", "n_h"),
        ),
        formulas=(
            "V_n = 60·τ·(Q_min − Q_l)/(4186.8·Δt_b)",
            "V_b = max(V_n − V_s, 0)",
            "τ_a = 4186.8·(V_s + V_t)·Δt_b/(60·(Q_min − Q_l))",
            "n_h = 3600·Q_min/(4·4186.8·(V_s + V_t)·Δt_b)",
        ),
        assumptions=(
            "The whole volume changes its temperature by the band. Water has 1000 kg/m³ and 4.187 kJ/(kg·K).",
            "A cycle is shortest when the load is half of the stage.",
        ),
        limitations=(
            "Only water that circulates when all valves are closed counts, not that behind control valves.",
            "A poorly mixed or layered tank uses its volume differently.",
            "The tank for defrosting an air source heat pump or for storage over hours needs its own design.",
        ),
        sources=(
            own(
                "Heat balance of the water in the circuit",
                "The surplus of the stage over the load heats or cools the water by the control band.",
            ),
        ),
        related=(
            "mechanical/N-7202",
            "mechanical/S-7002",
            "mechanical/N-1007",
        ),
        formula=_formula,
    )
)
