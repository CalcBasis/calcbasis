"""mechanical/N-3006 — natural ventilation by wind and warm air together."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    GRAVITY,
    NBS_141,
    NPTEL_VENTILATION,
    PRESSURE,
    air_density,
    air_pressure,
    own,
    two_openings,
)

CALC_ID = "mechanical/N-3006"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    rho_out = air_density(v["outdoor_temperature"], pressure)
    rho_in = air_density(v["indoor_temperature"], pressure)
    stack = GRAVITY * v["height"] * (rho_out - rho_in)
    difference = v["lower_coefficient"] - v["upper_coefficient"]
    wind = 0.5 * rho_out * v["wind_speed"] ** 2 * difference

    def flow(drive):
        first, second = (rho_out, rho_in) if drive >= 0.0 else (rho_in, rho_out)
        areas = v["lower_area"], v["upper_area"], v["discharge"]
        return math.copysign(two_openings(*areas, first, second, abs(drive)), drive)

    mass = flow(stack + wind)
    if stack * wind < 0.0:
        if abs(wind) > abs(stack):
            ctx.warn("reversed", "The wind is stronger than the stack effect and turns the flow round.")
        else:
            ctx.warn("wind_opposes", "The wind acts against the stack effect and reduces the flow.")
    out = {
        "volume_flow": 3600.0 * mass / rho_out,
        "mass_flow": mass,
        "stack_pressure": stack,
        "wind_pressure": wind,
        "total_pressure": stack + wind,
        "stack_flow": 3600.0 * flow(stack) / rho_out,
        "wind_flow": 3600.0 * flow(wind) / rho_out,
    }
    if stack * difference < 0.0:
        out["balance_wind"] = math.sqrt(-2.0 * stack / (rho_out * difference))
    if v["volume"] is not None:
        out["air_changes"] = abs(out["volume_flow"]) / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural ventilation by wind and stack effect together",
        version="1.0.0",
        summary=(
            "Air flow through low and high openings when warm air and wind act at the same time: the pressures "
            "are added, not the flows. Shows whether the wind helps, slows the flow or turns it round."
        ),
        keywords=(
            "combined wind and stack ventilation",
            "natural ventilation wind and buoyancy",
            "wind against stack effect",
            "flow reversal roof vent",
            "热压风压联合",
            "自然通风计算",
            "风压热压共同作用",
            "倒灌",
        ),
        inputs=(
            Param(
                "lower_area",
                "Free area of the lower openings.",
                unit="m**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_area",
                "Free area of the upper openings.",
                unit="m**2",
                symbol="A_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height between the middles of the lower and the upper openings.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_w", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "indoor_temperature",
                "Mean temperature of the air inside.",
                unit="degC",
                symbol="t_n",
                hard_min=-40.0,
                hard_max=300.0,
            ),
            Param(
                "wind_speed",
                "Speed of the wind that belongs to the pressure coefficients.",
                unit="m/s",
                symbol="V_w",
                hard_min=0.0,
            ),
            Param(
                "lower_coefficient",
                "Pressure coefficient at the lower openings.",
                symbol="C_p1",
                hard_min=-3.0,
                hard_max=1.5,
            ),
            Param(
                "upper_coefficient",
                "Pressure coefficient at the upper openings.",
                symbol="C_p2",
                hard_min=-3.0,
                hard_max=1.5,
            ),
            Param(
                "discharge",
                "Flow coefficient of the openings.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.4,
                soft_max=0.8,
                range_reason="0.6 to 0.7 for most openings, less with screens or louvres",
                default=0.65,
                default_reason="NBS Handbook 141 gives 0.6 to 0.7",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("volume_flow", "Flow of outdoor air. Negative: it enters at the top.", "m**3/h", "L_w"),
            Output("mass_flow", "Mass flow; negative downwards.", "kg/s", "m_a"),
            Output("stack_pressure", "Pressure difference by the difference of density.", "Pa", "Δp_s"),
            Output("wind_pressure", "Pressure difference by the wind, upwards positive.", "Pa", "Δp_w"),
            Output("total_pressure", "Sum of both.", "Pa", "Δp_t"),
            Output("stack_flow", "Flow by the stack effect alone.", "m**3/h", "L_s"),
            Output("wind_flow", "Flow by the wind alone.", "m**3/h", "L_v"),
            Output("balance_wind", "Wind speed at which an opposing wind just stops the flow.", "m/s", "V_b"),
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
        ),
        formulas=(
            "Δp_s = g·H·(ρ_w − ρ_n)",
            "Δp_w = (C_p1 − C_p2)·ρ_w·V_w²/2",
            "Δp_t = Δp_s + Δp_w",
            "m_a = ±√{|Δp_t|/[1/(2·ρ_1·(C_d·A_1)²) + 1/(2·ρ_2·(C_d·A_2)²)]}",
            "V_b = √{2·Δp_s/[ρ_w·(C_p2 − C_p1)]}",
            "L_w = 3600·m_a/ρ_w, n_a = |L_w|/V_r",
        ),
        assumptions=(
            "Two groups of openings; the air inside has one mean temperature and does not resist the flow.",
            ("When both act in the same direction the flow is the root of the sum of the squares of the single flows."),
        ),
        limitations=(
            "Near the wind speed of balance the flow is unsteady and can turn round with every gust.",
            "Hot fumes of a hall should not depend on the wind: put wind boards at roof vents or use fans.",
            "Pressure coefficients come from tests, tables or a flow simulation.",
        ),
        sources=(
            NPTEL_VENTILATION,
            NBS_141,
            own("Wind and stack pressures added", "Both pressures act on the same two openings."),
        ),
        related=(
            "mechanical/N-3004",
            "mechanical/N-3005",
        ),
        formula=_formula,
    )
)
