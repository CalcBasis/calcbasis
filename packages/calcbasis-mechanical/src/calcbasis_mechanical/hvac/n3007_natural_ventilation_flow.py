"""mechanical/N-3007 — air a hot workshop moves by stack effect."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50019_NATURAL

CALC_ID = "mechanical/N-3007"


def _formula(v, ctx):
    supply = v["supply_temperature"]
    density_in = 353.0 / (273.15 + supply)
    exhaust = v["exhaust_temperature"]
    out = {"supply_density": density_in}
    if exhaust is not None:
        rise = exhaust - supply
        if rise <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The air has to leave warmer than it comes in for the stack to move it.",
                hint="Give an outlet temperature above the temperature of the air that comes in.",
            )
        flow = v["heat_release"] / (0.28 * v["specific_heat"] * rise)
    else:
        room, coefficient = v["indoor_temperature"], v["effective_coefficient"]
        if room is None or coefficient is None:
            raise CalcError(
                "out_of_scope",
                "Either the outlet temperature, or the room temperature together with the effective heat "
                "coefficient, is needed.",
                hint="Give exhaust_temperature, or both indoor_temperature and effective_coefficient.",
            )
        rise = room - supply
        if rise <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The room has to be warmer than the air that comes in.",
                hint="Give a room temperature above the temperature of the air that comes in.",
            )
        flow = coefficient * v["heat_release"] / (0.28 * v["specific_heat"] * rise)
        exhaust = room + rise / max(coefficient, 1e-6) - rise
    out["exhaust_used"] = exhaust
    out["mass_flow"] = flow
    out["volume_flow"] = flow / density_in
    density_out = 353.0 / (273.15 + exhaust)
    inside = v["indoor_density"]
    if inside is None:
        inside = 353.0 / (273.15 + 0.5 * (supply + exhaust))
    out["indoor_density_used"] = inside
    buoyancy = density_in - inside
    if buoyancy <= 0.0:
        ctx.warn(
            "no_buoyancy",
            "The air inside is no lighter than the air outside, so the stack gives no pressure and no opening "
            "can be worked out.",
        )
    else:
        if v["inlet_height"] is not None:
            out["inlet_area"] = flow / (
                3600.0 * math.sqrt(2.0 * 9.81 * density_in * v["inlet_height"] * buoyancy / v["inlet_loss"])
            )
        if v["outlet_height"] is not None:
            out["outlet_area"] = flow / (
                3600.0 * math.sqrt(2.0 * 9.81 * density_out * v["outlet_height"] * buoyancy / v["outlet_loss"])
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air a hot workshop moves by stack effect and the area of its inlets and outlets (GB 50019 annex H)",
        version="1.0.0",
        summary=(
            "Air a hot workshop carries its heat away with, after annex H of GB 50019: the air follows from the "
            "heat given off and the rise between the inlet and the outlet, either with the temperature at the "
            "outlet or with the effective heat coefficient against the room temperature, and the openings follow "
            "from the pressure the stack gives at their height."
        ),
        keywords=(
            "natural ventilation of a hot shop",
            "stack ventilation air flow",
            "air inlet area",
            "roof ventilator area",
            "gravity ventilation",
            "自然通风换气量",
            "热压通风",
            "进风口面积",
            "排风口面积",
            "厂房自然通风",
        ),
        inputs=(
            Param(
                "heat_release",
                "Heat the room gives off into its air.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e9,
            ),
            Param(
                "supply_temperature",
                "Temperature of the air that comes in, which is the outdoor design temperature for ventilation.",
                unit="degC",
                symbol="t_wf",
                hard_min=-40.0,
                hard_max=45.0,
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the air that leaves at the outlet, after clause H.0.2. Leave it and the coefficient below out to have it taken from the room temperature instead.",
                unit="degC",
                symbol="t_p",
                hard_min=-10.0,
                hard_max=90.0,
                required=False,
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the work place, for the way of clause H.0.1-2.",
                unit="degC",
                symbol="t_n",
                hard_min=-10.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "effective_coefficient",
                "Effective heat coefficient m of clause H.0.3, which is the share of the heat that really reaches the work place. Hand it in with the room temperature to use the second way.",
                unit="1",
                symbol="m",
                hard_min=0.05,
                hard_max=1.5,
                required=False,
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure. The annex sets it at 1 kJ per kg and degree.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.0,
                default_reason="the value the annex sets",
            ),
            Param(
                "inlet_height",
                "Height of the middle of the inlet below the neutral plane. Leave it and the loss factor out not to work the inlet out.",
                unit="m",
                symbol="h_j",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "inlet_loss",
                "Loss factor of the inlet. A simple opening in a wall is about 2 and a louvre more.",
                unit="1",
                symbol="ξ_j",
                hard_min=0.1,
                hard_max=20.0,
                default=2.0,
                default_reason="a plain opening in a wall",
            ),
            Param(
                "outlet_height",
                "Height of the middle of the outlet above the neutral plane. Leave it and the loss factor out not to work the outlet out.",
                unit="m",
                symbol="h_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "outlet_loss",
                "Loss factor of the outlet, from the catalogue of the ventilator.",
                unit="1",
                symbol="ξ_p",
                hard_min=0.1,
                hard_max=20.0,
                default=2.5,
                default_reason="a plain roof ventilator",
            ),
            Param(
                "indoor_density",
                "Mean density of the air inside, for the pressure of the stack. Left out, it follows from the mean of the inlet and the outlet temperature.",
                unit="kg/m**3",
                symbol="ρ_np",
                hard_min=0.5,
                hard_max=2.0,
                required=False,
            ),
        ),
        outputs=(
            Output("mass_flow", "Air the room moves.", "kg/h", "G"),
            Output("volume_flow", "The same air, at the density it comes in with.", "m**3/h", "L"),
            Output("supply_density", "Density of the air that comes in.", "kg/m**3", "ρ_wf"),
            Output("indoor_density_used", "Mean density inside that the calculation worked with.", "kg/m**3", "ρ_u"),
            Output("inlet_area", "Free area the inlets need.", "m**2", "F_j"),
            Output("outlet_area", "Free area the outlets need.", "m**2", "F_p"),
            Output("exhaust_used", "Temperature at the outlet the calculation worked with.", "degC", "t_u"),
        ),
        formulas=(
            "G = Q/(α·c_p·(t_p − t_wf)), with α = 0.28",
            "G = m·Q/(α·c_p·(t_n − t_wf))",
            "F_j = G/(3600·√(2·g·ρ_wf·h_j·(ρ_wf − ρ_np)/ξ_j))",
            "F_p = G/(3600·√(2·g·ρ_p·h_p·(ρ_wf − ρ_np)/ξ_p))",
        ),
        assumptions=(
            "The room is in a steady state, with all the heat carried out by the air that leaves at the outlet.",
            "The wind is left out, which is what annex H does; clause 6.2 counts it apart where it helps.",
            (
                "Where no density is given, the air is taken as dry air at sea level, which is what the figure 353 "
                "stands for."
            ),
        ),
        limitations=(
            (
                "Annex H is for a hot workshop whose heat rises in a plume. A room with little heat is driven by the "
                "wind as much as by the stack, which this does not cover."
            ),
            (
                "The height above and below the neutral plane has to be known. Where the plane is is settled by the "
                "areas themselves, so the openings are usually sized by trying a height and checking it."
            ),
            (
                "The effective heat coefficient m comes from the three factors of clause H.0.3, which "
                "mechanical/N-3008 works out."
            ),
            (
                "The loss factors of the openings come from the catalogue of the louvre or the ventilator, not from "
                "the standard."
            ),
        ),
        sources=(GB_50019_NATURAL,),
        related=(
            "mechanical/N-3008",
            "mechanical/N-3001",
            "mechanical/N-3003",
            "mechanical/N-3006",
        ),
        formula=_formula,
    )
)
