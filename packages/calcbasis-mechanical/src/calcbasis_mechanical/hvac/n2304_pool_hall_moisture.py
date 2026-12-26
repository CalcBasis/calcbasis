"""mechanical/N-2304 — moisture a swimming pool hall gives off."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CJJ_122_MOISTURE

CALC_ID = "mechanical/N-2304"


def _formula(v, ctx):
    out = {}
    people = 0.001 * v["swimmers"] * v["crowd_factor"] * v["per_person"]
    out["people_moisture"] = people
    total = people
    if v["deck_area"] is not None:
        depression = v["dry_bulb"] - v["wet_bulb"]
        deck = 0.0171 * depression * v["deck_area"] * v["deck_share"]
        out["deck_moisture"] = deck
        total += deck
        if depression <= 0.0:
            ctx.warn(
                "air_saturated_hall",
                "The wet bulb of the hall reaches its dry bulb, so the air is saturated and the wet deck "
                "gives off nothing by this formula.",
            )
    if v["surface_area"] is not None and v["saturation_pressure"] is not None and v["vapour_pressure"] is not None:
        surface = (
            0.0075
            * (0.0178 + 0.0125 * v["air_velocity"])
            * (v["saturation_pressure"] - v["vapour_pressure"])
            * v["surface_area"]
            * v["pressure_ratio"]
        )
        out["surface_moisture"] = surface
        out["surface_rate"] = surface / v["surface_area"]
        total += surface
        if v["saturation_pressure"] <= v["vapour_pressure"]:
            ctx.warn(
                "air_saturated",
                "The vapour pressure of the hall reaches the saturation pressure of the water, so nothing "
                "evaporates by this formula.",
            )
    if v["fresh_air"] is not None and v["outdoor_moisture"] is not None and v["indoor_moisture"] is not None:
        fresh = (
            v["fresh_air"]
            * (v["outdoor_moisture"] * v["outdoor_density"] - v["indoor_moisture"] * v["indoor_density"])
            / 1000.0
        )
        out["fresh_air_moisture"] = fresh
        total += fresh
    out["total_moisture"] = total
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Moisture a swimming pool hall gives off, from the people, the wet deck, the water surface and the "
            "fresh air (CJJ 122 clause 9.5.2)"
        ),
        version="1.0.0",
        summary=(
            "Moisture the air of a swimming pool hall has to carry away, after clause 9.5.2 of CJJ 122: the "
            "people standing on the deck, the water film on the wet deck, the open surface of the pool and the "
            "fresh air brought in, which together set the size of the dehumidifying plant."
        ),
        keywords=(
            "swimming pool hall moisture",
            "evaporation from a pool surface",
            "wet deck evaporation",
            "dehumidification of a pool hall",
            "pool hall ventilation",
            "游泳池散湿量",
            "池水表面蒸发",
            "潮湿地面散湿",
            "泳池除湿",
            "泳池空调",
        ),
        inputs=(
            Param(
                "swimmers",
                "People on the deck that the moisture is worked out for. Clause 9.5.2 takes about a third of the swimming load and leaves the spectators out.",
                symbol="n",
                unit="1",
                hard_min=0.0,
                hard_max=5000.0,
                whole=True,
                default=0.0,
                default_reason="a pool with nobody in it",
            ),
            Param(
                "per_person",
                "Moisture one person gives off. The clause sets it at 120 g an hour.",
                unit="g/h",
                symbol="g",
                hard_min=0.0,
                default=120.0,
                default_reason="the value the clause sets",
            ),
            Param(
                "crowd_factor",
                "Crowd factor of the clause, which stands for the people not all being there at once. The clause sets it at 0.92.",
                unit="1",
                symbol="n_q",
                hard_min=0.1,
                hard_max=1.0,
                default=0.92,
                default_reason="the value the clause sets",
            ),
            Param(
                "deck_area",
                "Area of the wet deck around the pool, which leaves the dry part of the stands out.",
                unit="m**2",
                symbol="F",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "deck_share",
                "Share of the deck that is really wet, which the clause puts at 0.2 to 0.4.",
                unit="1",
                symbol="n_s",
                hard_min=0.0,
                hard_max=1.0,
                default=0.3,
                default_reason="the middle of the range the clause gives",
            ),
            Param(
                "dry_bulb",
                "Design dry bulb temperature of the air of the hall. Clause 9.5.1 keeps it at 28 °C to 30 °C.",
                unit="degC",
                symbol="t_g",
                hard_min=10.0,
                hard_max=45.0,
                default=29.0,
                default_reason="the middle of the range clause 9.5.1 asks for",
            ),
            Param(
                "wet_bulb",
                "Design wet bulb temperature of the air of the hall, which goes with that dry bulb and the humidity of 55 % to 65 % clause 9.5.1 asks for.",
                unit="degC",
                symbol="t_q",
                hard_min=5.0,
                hard_max=40.0,
                default=23.0,
                default_reason="29 °C at about 60 % relative humidity",
            ),
            Param(
                "surface_area",
                "Area of the open water surface.",
                unit="m**2",
                symbol="A_s",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "saturation_pressure",
                "Saturation pressure of the water vapour at the temperature of the pool water.",
                unit="Pa",
                symbol="P_b",
                hard_min=0.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "vapour_pressure",
                "Partial pressure of the water vapour in the air of the hall.",
                unit="Pa",
                symbol="P_q",
                hard_min=0.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "air_velocity",
                "Velocity of the air over the water surface, which the clause keeps at 0.2 m/s to 0.3 m/s.",
                unit="m/s",
                symbol="v_w",
                hard_min=0.0,
                hard_max=3.0,
                default=0.25,
                default_reason="the middle of the range the clause gives",
            ),
            Param(
                "pressure_ratio",
                "Standard atmospheric pressure divided by the pressure of the place, the B over B prime of the clause. It is 1 at sea level and above 1 higher up.",
                unit="1",
                symbol="B_r",
                hard_min=0.5,
                hard_max=3.0,
                default=1.0,
                default_reason="a place at sea level",
            ),
            Param(
                "fresh_air",
                "Fresh air the hall takes in all together. The clause reckons 30 m³ an hour for each person. Leave it and the four values below out not to count the fresh air.",
                unit="m**3/h",
                symbol="G_x",
                hard_min=0.0,
                hard_max=1000000.0,
                required=False,
            ),
            Param(
                "outdoor_moisture",
                "Moisture content of the outdoor air.",
                unit="g/kg",
                symbol="I_x",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "indoor_moisture",
                "Moisture content of the air of the hall.",
                unit="g/kg",
                symbol="I_sn",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "outdoor_density",
                "Density of the outdoor air.",
                unit="kg/m**3",
                symbol="δ_x",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "indoor_density",
                "Density of the air of the hall.",
                unit="kg/m**3",
                symbol="δ_n",
                hard_min=0.5,
                hard_max=2.0,
                default=1.17,
                default_reason="air at about 29 °C at sea level",
            ),
        ),
        outputs=(
            Output("people_moisture", "Moisture the people give off.", "kg/h", "W_1"),
            Output("deck_moisture", "Moisture the wet deck gives off.", "kg/h", "W_2"),
            Output("surface_moisture", "Moisture the open water surface gives off.", "kg/h", "W_s"),
            Output("fresh_air_moisture", "Moisture the fresh air brings in.", "kg/h", "W_4"),
            Output("total_moisture", "All of it together.", "kg/h", "W"),
            Output("surface_rate", "Moisture of the water surface for each m² of it.", "kg/(h*m**2)", "w_s"),
        ),
        formulas=(
            "W_1 = 0.001·n·n_q·g",
            "W_2 = 0.0171·(t_g − t_q)·F·n_s",
            "W_s = 0.0075·(0.0178 + 0.0125·v_w)·(P_b − P_q)·A_s·B_r",
            "W_4 = G_x·(I_x·δ_x − I_sn·δ_n)/1000",
        ),
        assumptions=(
            (
                "The hall is kept at the 28 °C to 30 °C and the 55 % to 65 % relative humidity that clause 9.5.1 asks "
                "for."
            ),
            "The water surface is still, with only the slow air of the clause over it.",
            (
                "The 0.0075 of the third formula turns the pressure difference from Pa into mmHg, which is the unit "
                "the coefficient beside it is written for."
            ),
        ),
        limitations=(
            (
                "Clause 9.5.2 is for an indoor pool of the ordinary kind. A pool with waves, slides or fountains "
                "throws far more water into the air than this."
            ),
            (
                "The moisture of the water surface comes out about twice what the evaporation formulas of ASHRAE give "
                "for the same water and air, so the result is on the safe side for the plant."
            ),
            (
                "The saturation pressure at the water temperature and the partial pressure in the hall have to be "
                "worked out from the state of the air first, for which thermal/D-1001 can be used."
            ),
            (
                "The clause writes the fresh air as the air for one person. The whole air of the hall has to be "
                "handed in here, and the term counts only what the fresh air brings in, not what the extract takes "
                "away."
            ),
        ),
        sources=(CJJ_122_MOISTURE,),
        related=(
            "mechanical/N-2305",
            "mechanical/N-2306",
            "mechanical/N-2303",
            "mechanical/N-5004",
        ),
        formula=_formula,
    )
)
