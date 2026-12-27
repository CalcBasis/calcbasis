"""mechanical/D-4210 — heating surface of a steam tube dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, WATER_HEAT, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-4210"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    ts, tv, tf = v["steam_temperature"], v["drying_temperature"], v["feed_temperature"]
    if not tf <= tv < ts:
        raise scope_error(
            CALC_ID,
            "the temperatures must rise from the feed over the drying material to the steam.",
            "Check the three temperatures.",
        )
    feed = v["feed_rate"]
    water = feed * (x1 - x2) / (1.0 - x2)
    warm = feed * ((1.0 - x1) * v["solid_specific_heat"] / 1000.0 + x1 * WATER_HEAT) * (tv - tf) / 3600.0
    boil = water * latent_heat(tv) / 3600.0
    duty = (warm + boil) * (1.0 + v["loss_share"])
    flux = v["coefficient"] * (ts - tv) / 1000.0
    area = duty / flux  # all of the steam heat passes the tubes, that for the sweep air and losses too
    tube = math.pi * v["tube_diameter"] / 1000.0 * v["tube_length"]
    count = math.ceil(area / tube - 1e-9)
    steam = 3600.0 * duty / latent_heat(ts)
    return {
        "area": area,
        "tubes": count,
        "evaporation": water,
        "heat_duty": duty,
        "warming_heat": warm,
        "steam_flow": steam,
        "steam_per_water": steam / water,
        "evaporation_per_area": water / area,
        "chosen_area": count * tube,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steam tube rotary dryer: heating surface and tubes",
        version="1.0.1",
        summary=(
            "Heating surface and number of steam tubes of a rotary or disc dryer that heats the material by "
            "contact, with the evaporation, the heat duty and the steam it uses."
        ),
        keywords=(
            "steam tube dryer",
            "indirect rotary dryer",
            "contact dryer area",
            "disc dryer",
            "paddle dryer area",
            "蒸汽管回转干燥机",
            "间接加热干燥",
            "列管式干燥机",
            "圆盘干燥机",
            "传导干燥面积",
        ),
        inputs=(
            positive("feed_rate", "Wet material fed.", "kg/h", "F_1"),
            share("initial_moisture", "Moisture of the feed, on wet basis.", "x_1"),
            share("final_moisture", "Moisture of the product, on wet basis.", "x_2"),
            positive("solid_specific_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=100.0
            ),
            Param(
                "drying_temperature",
                "Temperature of the material while it dries.",
                unit="degC",
                symbol="t_v",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "steam_temperature",
                "Condensing temperature of the steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=300.0,
            ),
            positive(
                "coefficient",
                "Heat transfer coefficient from the steam to the moving material, from a test or the maker.",
                "W/(m**2*K)",
                "U",
            ),
            positive("tube_diameter", "Outer diameter of a steam tube.", "mm", "d_a"),
            positive("tube_length", "Heated length of a tube.", "m", "L_t"),
            Param(
                "loss_share",
                "Heat lost and used to warm the sweep air, over the heat the material takes up. It passes through the "
                "tubes too, so it counts for the surface.",
                unit="1",
                symbol="y_q",
                required=False,
                default=0.0,
                default_reason="losses not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("area", "Heating surface needed.", "m**2", "A"),
            Output("tubes", "Number of tubes.", "1", "n_t"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("heat_duty", "Heat from the steam.", "kW", "q"),
            Output("warming_heat", "Heat that warms the material.", "kW", "q_h"),
            Output("steam_flow", "Steam.", "kg/h", "S"),
            Output("steam_per_water", "Steam per kg of water evaporated.", "1", "R_S"),
            Output("evaporation_per_area", "Water evaporated per area and hour.", "kg/(m**2*hour)", "R_A"),
            Output("chosen_area", "Surface of the whole number of tubes.", "m**2", "A_g"),
        ),
        formulas=(
            "m_v = F_1·(x_1 − x_2)/(1 − x_2)",
            "q_h = F_1·[(1 − x_1)·c_s/1000 + 4.186·x_1]·(t_v − t_F)/3600",
            "q = [q_h + m_v·r(t_v)/3600]·(1 + y_q)",
            "A = 1000·q/[U·(t_S − t_v)]",
            "n_t = ⌈1000·A/(π·d_a·L_t)⌉, A_g = n_t·π·d_a·L_t/1000",
            "S = 3600·q/r(t_S), R_S = S/m_v, R_A = m_v/A",
        ),
        assumptions=(
            (
                "The material has one temperature while it dries; the short stretch where it warms up is counted "
                "with the same difference."
            ),
        ),
        limitations=(
            (
                "The coefficient depends on the material, the speed and the filling and falls as the material "
                "gets dry. Only a test with the product gives a safe value."
            ),
            ("Bound water needs a higher temperature of the material towards the end."),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4102",
            "mechanical/D-4508",
        ),
        formula=_formula,
    )
)
