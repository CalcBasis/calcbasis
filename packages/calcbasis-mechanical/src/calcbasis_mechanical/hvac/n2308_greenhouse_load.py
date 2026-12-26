"""mechanical/N-2308 — heating and ventilation cooling of a greenhouse."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-2308"


def _formula(v, ctx):
    difference = v["inside_temperature"] - v["outside_temperature"]
    volume = v["floor_area"] * v["height"]
    density, heat = v["density"], v["specific_heat"]
    cover = v["cover_coefficient"] * v["cover_area"] * difference
    infiltration = density * heat * 1000.0 * v["air_changes"] * volume * difference / 3600.0
    gain = v["irradiance"] * v["transmittance"] * (1.0 - v["shading"]) * (1.0 - v["latent_share"]) * v["floor_area"]
    flow = 3600.0 * gain / (density * heat * 1000.0 * v["rise"])
    changes = flow / volume
    if changes > 60.0:
        ctx.warn(
            "very_large_flow",
            "The air comes to more than 60 air changes an hour, which is more than fans alone usually give. "
            "Shading or evaporative cooling is needed.",
        )
    if difference <= 0.0:
        ctx.warn("no_heating", "It is no colder outside than in, so the greenhouse needs no heat at that hour.")
    return {
        "heating_load": cover + infiltration,
        "cover_loss": cover,
        "infiltration_loss": infiltration,
        "heating_per_area": (cover + infiltration) / v["floor_area"],
        "sensible_gain": gain,
        "cooling_flow": flow,
        "cooling_changes": changes,
        "flow_per_area": flow / v["floor_area"],
        "volume": volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heating load of a greenhouse and the air it needs to keep the heat of the sun out",
        version="1.0.0",
        summary=(
            "Heat balance of a greenhouse: the heat it loses at night through its cover and by the air that leaks "
            "in, which gives the heating load, and the heat of the sun that comes through the cover by day, which "
            "gives the air that has to be blown through it to hold the temperature, with the shading that takes "
            "part of the sun away and the share of the sun that the plants turn into water vapour instead of "
            "heat."
        ),
        keywords=(
            "greenhouse heating load",
            "greenhouse ventilation cooling",
            "cover heat loss",
            "solar gain of a greenhouse",
            "shading of a greenhouse",
            "温室供暖负荷",
            "温室通风降温",
            "覆盖物传热",
            "温室太阳得热",
            "遮阳率",
        ),
        inputs=(
            Param(
                "cover_area",
                "Area of the cover: the roof and the walls together.",
                unit="m**2",
                symbol="A_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Area of the ground the greenhouse stands on.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cover_coefficient",
                "Heat transfer coefficient of the cover. About 6 W/(m²·K) for a single glass or film, 4 for a double film, 3 for twin wall sheet.",
                unit="W/(m**2*K)",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                default=6.0,
                default_reason="a single glass or film",
            ),
            Param(
                "inside_temperature",
                "Temperature to be held inside at night.",
                unit="degC",
                symbol="t_i",
                hard_min=0.0,
                hard_max=40.0,
                default=15.0,
                default_reason="a usual night temperature for vegetables",
            ),
            Param(
                "outside_temperature",
                "Design temperature outside at night.",
                unit="degC",
                symbol="t_o",
                hard_min=-40.0,
                hard_max=30.0,
            ),
            Param(
                "air_changes",
                "Air that leaks in at night, in air changes an hour. About 0.5 for a tight new house, 1 to 2 for an older one.",
                unit="1/h",
                symbol="N",
                hard_min=0.0,
                hard_max=20.0,
                default=1.0,
                default_reason="a greenhouse in fair condition",
            ),
            Param(
                "height",
                "Mean height of the greenhouse, for its volume.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                default=3.0,
                default_reason="a usual greenhouse",
            ),
            Param(
                "irradiance",
                "Solar irradiance on the cover at the hour the cooling is sized for.",
                unit="W/m**2",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1400.0,
                default=800.0,
                default_reason="a clear summer noon",
            ),
            Param(
                "transmittance",
                "Share of the sun that gets through the cover.",
                unit="1",
                symbol="τ",
                hard_min=0.0,
                hard_max=1.0,
                default=0.7,
                default_reason="a glass or film in service",
            ),
            Param(
                "shading",
                "Share of the sun that a screen or a wash keeps out. 0 with no shading.",
                unit="1",
                symbol="s",
                hard_min=0.0,
                hard_max=0.95,
                default=0.0,
                default_reason="no shading",
            ),
            Param(
                "latent_share",
                "Share of the sun inside that the plants turn into water vapour and that does not warm the air.",
                unit="1",
                symbol="λ",
                hard_min=0.0,
                hard_max=0.9,
                default=0.5,
                default_reason="a full crop",
            ),
            Param(
                "rise",
                "Temperature the air is allowed to rise by between the inlet and the outlet.",
                unit="degC",
                symbol="Δt",
                hard_min=1.0,
                hard_max=20.0,
                default=5.0,
                default_reason="a usual limit for a greenhouse",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.005,
                default_reason="dry air near room temperature",
            ),
        ),
        outputs=(
            Output("heating_load", "Heat the greenhouse needs at night.", "W", "Q_h"),
            Output("cover_loss", "Heat that goes out through the cover.", "W", "Q_c"),
            Output("infiltration_loss", "Heat that the leaking air takes out.", "W", "Q_v"),
            Output("heating_per_area", "Heating load per m² of ground.", "W/m**2", "q_h"),
            Output("sensible_gain", "Heat of the sun that warms the air inside.", "W", "Q_s"),
            Output("cooling_flow", "Air that has to be blown through to hold the rise.", "m**3/h", "L"),
            Output("cooling_changes", "That air in air changes an hour.", "1/h", "N_c"),
            Output("flow_per_area", "That air per m² of ground.", "m**3/(h*m**2)", "l"),
            Output("volume", "Volume of the greenhouse.", "m**3", "V"),
        ),
        formulas=(
            "Q_c = U·A_c·(t_i − t_o), Q_v = ρ·c_p·N·V·(t_i − t_o)/3600",
            "Q_h = Q_c + Q_v",
            "Q_s = I·τ·(1 − s)·(1 − λ)·A_f",
            "L = 3600·Q_s/(ρ·c_p·Δt)",
        ),
        assumptions=(
            "The greenhouse is one space at one temperature.",
            "The ground neither takes heat in nor gives it out over the night the load is worked out for.",
            (
                "By day the cover loses no heat, because the air inside is held near the air outside; where it is "
                "much warmer inside, that loss helps and the air worked out here is on the safe side."
            ),
            "The air that is blown through comes in at the temperature outside.",
        ),
        limitations=(
            (
                "The share of the sun that goes into water vapour depends on the crop, on how wet the soil is and on "
                "how far the plants have grown. Half is usual for a full crop, almost none for bare benches."
            ),
            (
                "Evaporative cooling, a wet wall or a fog system takes much of this heat away and cuts the air that "
                "is needed. This is the air for ventilation alone."
            ),
            ("The transmittance of a cover falls as it ages and gets dirty. Use a measured value where there is one."),
            (
                "Heating a greenhouse through the day, and the heat the lamps give, are not in this. Add them to the "
                "balance where they matter."
            ),
        ),
        sources=(
            own(
                "Heat balance of a greenhouse",
                "The cover loss and the air that leaks in give the heating load; the sun that gets through the cover, less what the plants turn into water vapour, gives the air that holds the temperature.",
            ),
        ),
        related=(
            "mechanical/N-2001",
            "mechanical/N-3001",
            "mechanical/N-3011",
            "mechanical/N-2110",
        ),
        formula=_formula,
    )
)
