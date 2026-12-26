"""mechanical/N-7011 — water temperature of radiant cooling without condensation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    JGJ_142,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    condensation_temperature,
    humidity_from,
    own,
    scope_error,
)

CALC_ID = "mechanical/N-7011"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    if wi <= 1e-6:
        raise scope_error(CALC_ID, "dry air has no dew point.", "Check the humidity of the room.")
    dew = condensation_temperature(pressure * wi / (MOLAR_RATIO + wi))
    lowest = dew + v["margin"]
    if lowest >= ti:
        raise scope_error(CALC_ID, "the room is too humid for cooling by its surfaces.", "Dry the air first.")
    ratio = v["surface_coefficient"] * v["resistance"]
    out = {
        "dew_point": dew,
        "lowest_surface": lowest,
        "lowest_water": lowest - ratio * (ti - lowest),
        "largest_flux": v["surface_coefficient"] * (ti - lowest),
    }
    if v["water_temperature"] is not None:
        surface = (v["water_temperature"] + ratio * ti) / (1.0 + ratio)
        out["surface_at_water"] = surface
        out["reserve"] = surface - dew
        if surface < lowest - 1e-9:
            ctx.warn("condensation_risk", "The surface comes closer to the dew point than the margin allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiant cooling without condensation: lowest water temperature",
        version="1.0.0",
        summary=(
            "Lowest temperature of the cold water of a cooled floor, ceiling or chilled beam at which the surface "
            "stays above the dew point of the room, with the heat it can take up then."
        ),
        keywords=(
            "radiant cooling condensation",
            "chilled ceiling water temperature",
            "dew point control",
            "chilled beam supply temperature",
            "cooled floor condensation",
            "辐射供冷防结露",
            "供水温度",
            "露点温度",
            "冷吊顶结露",
            "干式风机盘管",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            Param(
                "margin",
                "How much warmer than the dew point the surface has to stay.",
                unit="delta_degC",
                symbol="Δt_m",
                hard_min=0.0,
                hard_max=20.0,
                default=1.0,
                default_reason="JGJ 142-2012 names 1 to 2 °C",
            ),
            Param(
                "surface_coefficient",
                "Coefficient of heat transfer between the surface and the room, see mechanical/N-7004.",
                unit="W/(m**2*K)",
                symbol="α_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance",
                "Thermal resistance between the water and the surface.",
                unit="m**2*K/W",
                symbol="R_w",
                hard_min=0.0,
            ),
            Param(
                "water_temperature",
                "Temperature of the water entering, to check it.",
                unit="degC",
                symbol="t_wg",
                hard_min=0.0,
                hard_max=50.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("dew_point", "Dew point of the air in the room.", "degC", "t_dp"),
            Output("lowest_surface", "Lowest temperature of the surface.", "degC", "t_sm"),
            Output("lowest_water", "Lowest temperature of the water entering.", "degC", "t_wm"),
            Output("largest_flux", "Heat per area that the surface takes up at these temperatures.", "W/m**2", "q_m"),
            Output("surface_at_water", "Temperature of the surface at the given water.", "degC", "t_s"),
            Output("reserve", "Distance of this surface from the dew point.", "delta_degC", "Δt_r"),
        ),
        formulas=(
            "W_sat(t_dp) = W_i",
            "t_sm = t_dp + Δt_m",
            "t_wm = t_sm − α_t·R_w·(t_i − t_sm)",
            "q_m = α_t·(t_i − t_sm)",
            "t_s = (t_wg + α_t·R_w·t_i)/(1 + α_t·R_w)",
            "Δt_r = t_s − t_dp",
        ),
        assumptions=(
            ("The coldest place is where the water enters, with the heat flowing straight from the room to the water."),
            "Air and other surfaces have the same temperature.",
        ),
        limitations=(
            "Above the pipes the surface is colder than its mean: take the resistance at that place.",
            "Valves, manifolds and bare pipes have the temperature of the water: insulate them.",
            "People, open windows and doors raise the dew point quickly, so the controls have to follow it.",
        ),
        sources=(
            JGJ_142,
            own("Resistances in series", "The same heat passes from the room to the surface and on to the water."),
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-7004",
            "mechanical/N-7006",
            "mechanical/N-5207",
            "mechanical/D-1002",
        ),
        formula=_formula,
    )
)
