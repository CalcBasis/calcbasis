"""mechanical/D-4505 — size and speed of a drum dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BALANCE,
    DRUM_DRYER,
    IF97,
    WATER_HEAT,
    latent_heat,
    positive,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-4505"

MMHG = 0.133322387415  # kPa


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    tf, tv, th = v["feed_temperature"], v["film_temperature"], v["steam_temperature"]
    if not tf <= tv < th:
        raise scope_error(
            CALC_ID,
            "the temperatures must rise from the feed over the film to the steam.",
            "Check the three temperatures.",
        )
    if v["wetted_share"] <= 0.0:
        raise scope_error(CALC_ID, "the film must cover a part of the drum.", "Usual shares are 0.6 to 0.8.")
    feed = v["feed_rate"]
    water = feed * (x1 - x2) / (1.0 - x2)
    specific = (1.0 - x1) * v["solid_specific_heat"] / 1000.0 + x1 * WATER_HEAT
    duty = (feed * specific * (tv - tf) + water * latent_heat(tv)) / 3600.0
    by_heat = 1000.0 * duty / (v["coefficient"] * (th - tv))
    area = by_heat
    out = {}
    if (v["air_velocity"] is None) != (v["vapor_pressure_difference"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of the air needs air_velocity and vapor_pressure_difference together.",
            hint="Leave both out when the film boils.",
        )
    if v["air_velocity"] is not None:
        flux = 1.14e-5 * v["air_velocity"] ** 0.8 * v["vapor_pressure_difference"] / MMHG * 3600.0
        out["area_for_vapor"] = water / flux
        area = max(area, out["area_for_vapor"])
    surface = area / v["wetted_share"]
    drums = v["drums"]
    d = (surface / (drums * math.pi * v["length_ratio"])) ** 0.5
    length = v["length_ratio"] * d
    out |= {
        "evaporation": water,
        "heat_duty": duty,
        "area_for_heat": by_heat,
        "film_area": area,
        "drum_surface": surface,
        "drum_diameter": 1000.0 * d,
        "drum_length": length,
        "evaporation_per_area": water / area,
    }
    if v["film_thickness"] is not None and v["film_density"] is not None:
        # wet feed laid on the drums per minute over the film mass of one turn
        turn = surface * v["film_thickness"] / 1000.0 * v["film_density"]
        speed = feed / 60.0 / turn
        out["speed"] = speed
        out["contact_time"] = 60.0 * v["wetted_share"] / speed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drum dryer: surface, diameter and speed of the drums",
        version="1.0.0",
        summary=(
            "Evaporation, heated surface, diameter and length of the drums of a drum dryer that dries a liquid or "
            "paste as a thin film, with the speed that lays down the feed."
        ),
        keywords=(
            "drum dryer area",
            "double drum dryer",
            "roller dryer",
            "drum dryer speed",
            "film drying",
            "滚筒干燥器",
            "双滚筒干燥机",
            "滚筒刮板干燥",
            "滚筒面积",
            "滚筒转速",
            "膜状干燥",
        ),
        inputs=(
            positive("feed_rate", "Wet feed.", "kg/h", "F"),
            share("initial_moisture", "Moisture of the feed, on wet basis.", "x_1"),
            share("final_moisture", "Moisture of the product, on wet basis.", "x_2"),
            positive("solid_specific_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=300.0
            ),
            Param(
                "film_temperature",
                "Temperature of the film while it dries.",
                unit="degC",
                symbol="t_v",
                hard_min=0.01,
                hard_max=300.0,
            ),
            Param(
                "steam_temperature",
                "Condensing temperature of the steam in the drum.",
                unit="degC",
                symbol="t_s",
                hard_min=0.02,
                hard_max=350.0,
            ),
            positive(
                "coefficient",
                "Overall heat transfer coefficient from the steam to the surface of the film.",
                "W/(m**2*K)",
                "U",
            ),
            share(
                "wetted_share",
                "Part of the drum surface that carries film.",
                "y_d",
                required=False,
                default=0.7,
                default_reason="about 0.69 in the exercise of the source",
            ),
            Param(
                "drums",
                "Number of drums.",
                symbol="n_d",
                hard_min=1,
                whole=True,
                required=False,
                default=2,
                default_reason="double drum dryer",
                hard_max=4,
            ),
            positive(
                "length_ratio",
                "Length of a drum over its diameter.",
                "1",
                "R_L",
                required=False,
                default=2.2,
                default_reason="proportions of the exercise in the source",
                hard_max=20.0,
            ),
            positive(
                "air_velocity",
                "Velocity of the air along the film, when the film does not boil.",
                "m/s",
                "u_a",
                required=False,
            ),
            positive(
                "vapor_pressure_difference",
                "Vapour pressure at the film less that in the air, with the velocity.",
                "kPa",
                "Δp_v",
                required=False,
            ),
            positive("film_thickness", "Thickness of the wet film, for the speed.", "mm", "δ_f", required=False),
            positive("film_density", "Density of the wet feed, for the speed.", "kg/m**3", "ρ_F", required=False),
        ),
        outputs=(
            Output("film_area", "Drum surface under the film.", "m**2", "A"),
            Output("drum_surface", "Surface of all drums.", "m**2", "A_d"),
            Output("drum_diameter", "Diameter of a drum.", "mm", "D"),
            Output("drum_length", "Length of a drum.", "m", "L"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("heat_duty", "Heat into the film.", "kW", "Q"),
            Output("area_for_heat", "Film surface that passes this heat.", "m**2", "A_h"),
            Output("area_for_vapor", "Film surface from which the air takes the vapour.", "m**2", "A_v"),
            Output("evaporation_per_area", "Water evaporated per film surface.", "kg/(m**2*hour)", "m_A"),
            Output("speed", "Speed at which the film takes the whole feed.", "rpm", "N"),
            Output("contact_time", "Time of the film on the drum.", "s", "t_c"),
        ),
        formulas=(
            "m_v = F·(x_1 − x_2)/(1 − x_2)",
            "Q = {F·[(1 − x_1)·c_s/1000 + 4.186·x_1]·(t_v − t_F) + m_v·r(t_v)}/3600",
            "A_h = 1000·Q/[U·(t_s − t_v)]",
            "A_v = m_v/[3600·1.14e-5·u_a^0.8·Δp_v/0.133322], A = max(A_h, A_v)",
            "A_d = A/y_d, D = 1000·[A_d/(n_d·π·R_L)]^½, L = R_L·D/1000",
            "N = F/(60·A_d·ρ_F·δ_f/1000), t_c = 60·y_d/N, m_A = m_v/A",
        ),
        assumptions=(
            ("All feed sticks to the drums as an even film."),
            ("The film stays at one temperature while its water evaporates."),
        ),
        limitations=(
            (
                "The coefficient falls with the thickness and the dryness of the film; take it from a test on a "
                "small drum."
            ),
            ("Whether the product is dry after the contact time is a matter of the test too."),
        ),
        sources=(
            DRUM_DRYER,
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-4210",
            "mechanical/D-4101",
            "mechanical/D-1107",
            "mechanical/D-4503",
        ),
        formula=_formula,
    )
)
