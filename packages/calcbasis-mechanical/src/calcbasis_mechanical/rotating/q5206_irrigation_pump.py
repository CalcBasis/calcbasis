"""mechanical/Q-5206 — irrigation pump: flow, power and fuel or electricity."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G

CALC_ID = "mechanical/Q-5206"


def _formula(v, ctx):
    volume = 10.0 * v["area"] * v["water_depth"] / v["application_efficiency"]
    hours = v["days"] * v["hours_per_day"]
    flow = volume / hours
    power = 1000.0 * G * flow / 3600.0 * v["head"] / v["pump_efficiency"] / 1000.0
    energy = power * hours / v["drive_efficiency"]
    out = {
        "flow": flow,
        "volume": volume,
        "shaft_power": power,
        "energy": energy,
        "energy_per_volume": energy / volume,
    }
    if v["fuel_heat"] is not None:
        out["fuel_volume"] = energy / v["fuel_heat"]
        out["fuel_rate"] = out["fuel_volume"] / hours
        if v["drive_efficiency"] > 0.55:
            ctx.warn("engine_efficiency", "No normal engine turns more than about half of the fuel heat into work.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Irrigation pump: flow, power and fuel or electricity",
        version="1.0.0",
        summary="Flow of an irrigation pump from the field, the water depth per turn and the hours of running, with shaft power, volume and the electricity or fuel for the turn.",
        keywords=(
            "irrigation pump",
            "irrigation water requirement flow",
            "diesel pump fuel consumption",
            "pumping energy per hectare",
            "灌溉水泵",
            "灌水定额",
            "柴油机水泵油耗",
            "农田灌溉",
            "抽水耗电",
        ),
        inputs=(
            Param("area", "Irrigated area.", unit="hectare", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "water_depth",
                "Net water depth that the crop gets in one turn.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "application_efficiency",
                "Share of the pumped water that reaches the roots.",
                symbol="η_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "days",
                "Days for one turn over the whole field.",
                unit="day",
                symbol="t_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours_per_day",
                "Running hours per day.",
                unit="hour",
                symbol="t_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=24.0,
            ),
            Param(
                "head",
                "Total head of the pump, with the pressure at the sprinklers.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_efficiency",
                "Efficiency of the pump.",
                symbol="η_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of motor or engine with its gear, from the energy bought to the shaft.",
                symbol="η_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "fuel_heat",
                "Heating value of one litre of fuel; leave it out for an electric motor.",
                unit="kW*hour/L",
                symbol="q_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow", "Flow of the pump.", "m**3/h", "Q"),
            Output("volume", "Water pumped in one turn.", "m**3", "V"),
            Output("shaft_power", "Power at the pump shaft.", "kW", "P"),
            Output("energy", "Electricity or fuel energy for one turn.", "kW*hour", "E"),
            Output("energy_per_volume", "Energy per cubic metre of water.", "kW*hour/m**3", "e"),
            Output("fuel_volume", "Fuel for one turn.", "L", "V_f"),
            Output("fuel_rate", "Fuel per running hour.", "L/hour", "q_h"),
        ),
        formulas=(
            "V = A·d/η_a, Q = V/(t_d·t_h)",
            "P = ρ·g·Q·H/η_p, ρ = 1000 kg/m³",
            "E = P·t_d·t_h/η_d, e = E/V",
            "V_f = E/q_f, q_h = V_f/(t_d·t_h)",
        ),
        assumptions=(
            "Water of 1000 kg/m³.",
            "Flow and head stay the same over the turn.",
        ),
        limitations=(
            "The water need of the crop comes from climate and soil and is an input.",
            "Rain and stored soil water are not counted.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-4207",
            "mechanical/Q-1107",
        ),
        formula=_formula,
    )
)
