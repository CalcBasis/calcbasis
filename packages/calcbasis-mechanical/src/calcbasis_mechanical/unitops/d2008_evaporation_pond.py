"""mechanical/D-2008 — area of an evaporation pond."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error, share

CALC_ID = "mechanical/D-2008"


def _formula(v, ctx):
    c1, c2 = v["feed_concentration"], v["end_concentration"]
    if c1 >= c2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the brine must leave the pond stronger than it comes in.",
            hint="Check the two concentrations.",
        )
    net = v["brine_factor"] * v["water_evaporation"] - v["rain"]
    if net <= 0.0:
        raise scope_error(CALC_ID, "it rains as much as the brine evaporates.", "Use the dry season or a covered pond.")
    flow = v["feed_flow"]
    water = flow * (1.0 - c1 / c2)
    area = 1000.0 * water / net
    seeped = v["seepage"] * area / 1000.0
    product = flow * c1 / c2 - seeped
    if product < 0.0:
        raise scope_error(
            CALC_ID,
            "more brine would seep into the ground than is left at the end concentration.",
            "Line the pond or stop at a lower concentration.",
        )
    return {
        "pond_area": area,
        "net_evaporation": net,
        "water_evaporated": water,
        "brine_out": product,
        "salt_lost": seeped * c2 / (flow * c1),
        "salt_out": product * c2,
        "holding_time": area * v["brine_depth"] / flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Area of an evaporation or salt pond",
        version="1.0.0",
        summary=(
            "Pond area that concentrates a brine by the sun and the wind, from the evaporation of fresh water, "
            "the rain and the seepage, with the brine and the salt that leave and the holding time."
        ),
        keywords=(
            "evaporation pond",
            "salt pond",
            "solar salt",
            "brine concentration pond",
            "brine disposal",
            "盐田",
            "蒸发塘",
            "晒盐",
            "浓盐水",
            "蒸发池面积",
        ),
        inputs=(
            positive("feed_flow", "Brine that comes in.", "m**3/day", "Q_1"),
            positive("feed_concentration", "Salt in the brine that comes in.", "kg/m**3", "c_1"),
            positive(
                "end_concentration",
                "Salt in the brine of the pond, which is also that of the brine that leaves.",
                "kg/m**3",
                "c_2",
            ),
            positive(
                "water_evaporation", "Evaporation of fresh water at the site, mean of the season.", "mm/day", "E_w"
            ),
            share(
                "brine_factor",
                "Evaporation of the brine over that of fresh water. It is about the water activity of the brine.",
                "f_b",
                hard_min_exclusive=True,
            ),
            Param(
                "rain",
                "Rain on the pond, mean of the season.",
                unit="mm/day",
                symbol="P_r",
                required=False,
                default=0.0,
                default_reason="dry season",
                hard_min=0.0,
            ),
            Param(
                "seepage",
                "Brine that seeps into the ground.",
                unit="mm/day",
                symbol="s_g",
                required=False,
                default=0.0,
                default_reason="lined pond",
                hard_min=0.0,
            ),
            positive(
                "brine_depth",
                "Mean depth of the brine.",
                "m",
                "h_b",
                required=False,
                default=0.3,
                default_reason="only the holding time depends on it",
            ),
        ),
        outputs=(
            Output("pond_area", "Water surface of the pond.", "m**2", "A"),
            Output("net_evaporation", "Evaporation of the brine less the rain.", "mm/day", "E_n"),
            Output("water_evaporated", "Net water loss to the air.", "m**3/day", "Q_w"),
            Output("brine_out", "Brine that leaves.", "m**3/day", "Q_2"),
            Output("salt_lost", "Share of the salt that seeps away.", "1", "y_l"),
            Output("salt_out", "Salt that leaves with the brine.", "kg/day", "m_s"),
            Output("holding_time", "Holding time.", "day", "t_h"),
        ),
        formulas=(
            "E_n = f_b·E_w − P_r",
            "Q_w = Q_1·(1 − c_1/c_2)",
            "A = 1000·Q_w/E_n",
            "Q_2 = Q_1·c_1/c_2 − s_g·A/1000",
            "y_l = s_g·A·c_2/(1000·Q_1·c_1)",
            "m_s = Q_2·c_2",
            "t_h = A·h_b/Q_1",
        ),
        assumptions=(("The pond is well mixed and the state is steady. Volumes of water and brine add up."),),
        limitations=(
            (
                "Use several ponds in a row for a strong brine: only the last one then loses evaporation to the "
                "high salt content."
            ),
            ("Dikes and freeboard add to the area, and a wet year needs a reserve."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-1203",
            "mechanical/D-3001",
        ),
        formula=_formula,
    )
)
