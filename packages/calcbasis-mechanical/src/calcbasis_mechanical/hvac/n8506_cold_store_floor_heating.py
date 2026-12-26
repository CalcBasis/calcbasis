"""mechanical/N-8506 — heat a ventilated cold store floor needs."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50072_FLOOR

CALC_ID = "mechanical/N-8506"


def _formula(v, ctx):
    area = v["floor_area"]
    floor = v["floor_temperature"]
    loss = area * (floor - v["room_temperature"]) * v["floor_transmittance"]
    transmittance = 1.0 / (3.2 / v["soil_conductivity"] + v["added_resistance"])
    gain = area * (v["soil_temperature"] - floor) * transmittance
    factor = 1.15 if v["annual_mean"] >= 10.0 else 1.0
    duty = factor * (loss - gain) * 24.0 / v["running_hours"]
    out = {
        "floor_loss": loss,
        "soil_gain": gain,
        "soil_transmittance": transmittance,
        "climate_factor": factor,
        "heating_duty": duty,
        "duty_per_area": duty / area,
    }
    if duty <= 0.0:
        ctx.warn(
            "no_heating_needed",
            "The soil gives the floor more heat than it loses into the room, so by this annex the ducts need "
            "no warm air at all.",
        )
    else:
        rise = v["supply_air"] - v["return_air"]
        if rise <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The air has to leave the ducts colder than it comes in.",
                hint="Give a supply temperature above the return temperature.",
            )
        out["air_flow"] = 1.15 * 3.6 * duty / (v["air_heat"] * v["air_density"] * rise)
    if v["running_hours"] < 4.0:
        ctx.warn(
            "hours_below_annex",
            "Clause A.0.2 wants the system to run at least four hours a day.",
        )
    if floor < 1.0 or floor > 2.0:
        ctx.warn(
            "floor_outside_range",
            "Clause A.0.4 wants the heating layer kept at 1 °C to 2 °C.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat a ventilated floor of a cold store needs, and the air that carries it (GB 50072-2021 annex A)",
        version="1.0.0",
        summary=(
            "Heat the ventilated floor of a cold store has to be given so that the ground under it does not "
            "freeze and heave, after annex A of GB 50072-2021: the floor loses heat upwards into the cold room "
            "and gets some of it back from the ground, and the difference, raised for the hours the system really "
            "runs and for the climate, is what the warm air blown through the ducts has to carry in."
        ),
        keywords=(
            "cold store floor heating",
            "frost heave of a cold store",
            "ventilated floor",
            "ground heating of a freezer",
            "floor duct air flow",
            "冷库地面防冻",
            "地面通风",
            "架空地面",
            "冻胀",
            "地面加热量",
        ),
        inputs=(
            Param(
                "floor_area",
                "Area of the floor that is ventilated.",
                unit="m**2",
                symbol="F_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "floor_temperature",
                "Temperature the heating layer of the floor is kept at. Clause A.0.4 wants 1 °C to 2 °C.",
                unit="degC",
                symbol="t_r",
                hard_min=-5.0,
                hard_max=20.0,
                default=1.5,
                default_reason="the middle of the range clause A.0.4 asks for",
            ),
            Param(
                "room_temperature",
                "Temperature of the cold room above the floor.",
                unit="degC",
                symbol="t_n",
                hard_min=-40.0,
                hard_max=15.0,
            ),
            Param(
                "soil_temperature",
                "Temperature of the soil 3.2 m down. Clause A.0.5 takes the mean of the two coldest months of the year at that depth from its table A.0.5, and where there is no such figure, the yearly mean air temperature less 2 K.",
                unit="degC",
                symbol="t_tu",
                hard_min=-15.0,
                hard_max=30.0,
            ),
            Param(
                "floor_transmittance",
                "Heat transfer coefficient of the floor above the heating layer, through its insulation.",
                unit="W/(m**2*K)",
                symbol="K_d",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "soil_conductivity",
                "Thermal conductivity of the soil, from table A.0.1. The table gives 0.84 W per m and degree for silty clay.",
                unit="W/(m*K)",
                symbol="λ_tu",
                hard_min=0.1,
                hard_max=5.0,
                default=0.84,
                default_reason="silty clay, the value of table A.0.1",
            ),
            Param(
                "added_resistance",
                "Resistance of any layer between the heating layer and the soil, on top of the soil itself.",
                unit="m**2*K/W",
                symbol="R_a",
                hard_min=0.0,
                hard_max=20.0,
                default=0.0,
                default_reason="nothing between the heating layer and the soil",
            ),
            Param(
                "annual_mean",
                "Yearly mean outdoor temperature of the place, which sets the factor a of clause A.0.2: 1 below 10 °C and 1.15 at 10 °C or above.",
                unit="degC",
                symbol="t_a",
                hard_min=-20.0,
                hard_max=35.0,
            ),
            Param(
                "running_hours",
                "Hours a day the system really runs. Clause A.0.2 wants at least 4.",
                unit="h",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=24.0,
                default=24.0,
                default_reason="a system that runs all day",
            ),
            Param(
                "air_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="C_k",
                hard_min=0.9,
                hard_max=1.2,
                default=1.01,
                default_reason="air at the temperature of the ducts",
            ),
            Param(
                "air_density",
                "Density of the air in the ducts.",
                unit="kg/m**3",
                symbol="ρ_k",
                hard_min=0.5,
                hard_max=2.0,
                default=1.25,
                default_reason="air at about 10 °C at sea level",
            ),
            Param(
                "supply_air",
                "Temperature the air is blown into the ducts at. Clause A.0.7 wants about 10 °C.",
                unit="degC",
                symbol="t_s",
                hard_min=0.0,
                hard_max=40.0,
                default=10.0,
                default_reason="the value clause A.0.7 asks for",
            ),
            Param(
                "return_air",
                "Temperature the air leaves the ducts at. Clause A.0.7 wants about 5 °C.",
                unit="degC",
                symbol="t_p",
                hard_min=-5.0,
                hard_max=35.0,
                default=5.0,
                default_reason="the value clause A.0.7 asks for",
            ),
        ),
        outputs=(
            Output("floor_loss", "Heat the heating layer loses up into the cold room.", "W", "Q_r"),
            Output("soil_gain", "Heat the heating layer gets back from the soil.", "W", "Q_tu"),
            Output("heating_duty", "Heat the air has to carry into the ducts.", "W", "Q_f"),
            Output(
                "soil_transmittance",
                "Heat transfer coefficient from the soil to the heating layer.",
                "W/(m**2*K)",
                "K_tu",
            ),
            Output("air_flow", "Air the ducts need.", "m**3/h", "V_s"),
            Output("climate_factor", "Factor a of clause A.0.2 for the climate of the place.", "1", "a"),
            Output("duty_per_area", "Heat for each m² of ventilated floor.", "W/m**2", "q"),
        ),
        formulas=(
            "Q_r = F_d·(t_r − t_n)·K_d",
            "Q_tu = F_d·(t_tu − t_r)·K_tu",
            "K_tu = 1/(3.2/λ_tu + R_a)",
            "Q_f = a·(Q_r − Q_tu)·24/T",
            "V_s = 1.15·3.6·Q_f/(C_k·ρ_k·(t_s − t_p))",
        ),
        assumptions=(
            "The heat flows straight down through 3.2 m of soil, which is the thickness clause A.0.6 sets.",
            ("The soil stays at the temperature given all through the year, which is what the depth of 3.2 m is for."),
            "The 1.15 of clause A.0.7 is the margin on the air flow for the losses of the ducts themselves.",
        ),
        limitations=(
            (
                "Annex A is for a floor ventilated with warm air. A floor heated by cables or by pipes is sized "
                "another way."
            ),
            (
                "Table A.0.1 of the standard gives the thermal properties of a few soils, taken from a book of 1981. "
                "A soil that is wetter or looser than those conducts differently."
            ),
            (
                "The soil under a store that has run for years is colder than the undisturbed soil this takes, so the "
                "heat really needed can be more than this in the first years."
            ),
            (
                "Where the soil temperature of the place is not in table A.0.5, clause A.0.5 falls back on the yearly "
                "mean air temperature less 2 K, which is a rough figure."
            ),
        ),
        sources=(GB_50072_FLOOR,),
        related=(
            "mechanical/N-8502",
            "mechanical/N-8503",
            "mechanical/N-8501",
            "mechanical/N-8504",
        ),
        formula=_formula,
    )
)
