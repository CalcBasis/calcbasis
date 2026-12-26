"""mechanical/Y-7207 — cooling water flow of an injection mould."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_BALANCE, round_area

CALC_ID = "mechanical/Y-7207"


def _formula(v, ctx):
    heat = v["shot_mass"] / 1000.0 * v["enthalpy_drop"] * (1.0 - v["other_loss"] / 100.0) / v["cycle_time"]
    per_degree = v["density"] * v["specific_heat"]
    flow = heat / (per_degree * v["water_rise"])  # m³/s
    bore, circuits = v["channel_diameter"] / 1000.0, v["circuits"]
    viscosity = v["viscosity"] / 1e6
    reynolds = 4.0 * flow / (math.pi * bore * viscosity * circuits)
    turbulent = 1000.0 * math.pi * bore * viscosity * circuits
    if reynolds < 4000.0:
        ctx.warn("not_turbulent", "At this flow the water is not fully turbulent; use the larger flow given.")
    return {
        "heat_flow": heat,
        "water_flow": 60000.0 * flow,
        "speed": flow / circuits / round_area(bore),
        "reynolds": reynolds,
        "turbulent_flow": 60000.0 * turbulent,
        "real_rise": heat / (per_degree * max(flow, turbulent)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling water flow of an injection mould",
        version="1.0.0",
        summary="Heat of the plastic per cycle, water flow for an allowed temperature rise, speed and Reynolds number in the channels and the flow needed for turbulence.",
        keywords=(
            "mould cooling",
            "cooling water",
            "turbulent flow",
            "temperature control",
            "模具冷却",
            "冷却水量",
            "冷却水道",
            "模温",
        ),
        inputs=(
            Param("shot_mass", "Plastic of one shot.", unit="g", symbol="m_s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "enthalpy_drop",
                "Heat given off by one kilogram from melt to ejection.",
                unit="kJ/kg",
                symbol="Δh",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cycle_time", "Cycle time.", unit="s", symbol="t_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "other_loss",
                "Share of the heat that leaves by other ways.",
                unit="percent",
                symbol="x_o",
                required=False,
                default=0.0,
                default_reason="all heat into the water",
                hard_min=0.0,
                hard_max=95.0,
            ),
            Param(
                "water_rise",
                "Allowed rise of the water temperature.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "channel_diameter",
                "Diameter of the channels.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "circuits",
                "Circuits side by side.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one circuit",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "viscosity",
                "Kinematic viscosity of the coolant.",
                unit="mm**2/s",
                symbol="ν",
                required=False,
                default=1.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the coolant.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat of the coolant.",
                unit="kJ/(kg*K)",
                symbol="c_w",
                required=False,
                default=4.18,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_flow", "Heat flow into the coolant.", "kW", "P"),
            Output("water_flow", "Flow for the allowed rise, all circuits.", "L/min", "Q"),
            Output("speed", "Speed in the channels at this flow.", "m/s", "v"),
            Output("reynolds", "Reynolds number at this flow.", "1", "Re"),
            Output("turbulent_flow", "Flow for a Reynolds number of 4000, all circuits.", "L/min", "Q_t"),
            Output("real_rise", "Rise at the larger of the two flows.", "delta_degC", "ΔT_r"),
        ),
        formulas=(
            "P = m_s·Δh·(1 − x_o)/t_c",
            "Q = P/(ρ·c_w·ΔT)",
            "Re = 4·Q/(π·d·ν·n), Q_t = π·d·ν·n·4000/4",
        ),
        assumptions=(
            "The mould is in a steady state.",
            "All circuits get the same flow.",
        ),
        limitations=(
            "The wall temperature of the mould also depends on the distance of the channels, which is not checked here.",
            "Pressure drop and pump are separate checks, for example with mechanical/P-304.",
            "Flow between Reynolds numbers of 2300 and 4000 is uncertain.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Y-7202",
            "mechanical/Y-7106",
            "mechanical/P-304",
        ),
        formula=_formula,
    )
)
