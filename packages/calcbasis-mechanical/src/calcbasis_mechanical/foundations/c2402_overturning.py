"""mechanical/C-2402 — Safety of a footing against overturning (JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, gb50135, hk_foundations, jgj6, positive, zero

CALC_ID = "mechanical/C-2402"


def _formula(v, ctx):
    b, k = v["width"], v["required_safety"]
    distance = b / 2.0 if v["column_distance"] is None else v["column_distance"]
    if distance > b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column stands outside the base.",
            hint="column_distance is measured from the edge about which the footing tips.",
        )
    load = v["column_load"] + v["footing_weight"]
    hold = v["column_load"] * distance + v["footing_weight"] * b / 2.0
    tip = v["moment"] + v["horizontal_force"] * v["force_height"]
    if tip <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing tips the footing.",
            hint="Give moment, or horizontal_force together with force_height.",
        )
    safety = hold / tip
    arm = (hold - tip) / load
    if safety < k * (1.0 - 1e-9):
        ctx.warn("overturning", f"The safety against overturning is {safety:.3g}, below the required {k:g}.")
    return {
        "safety": safety,
        "utilization": k / safety,
        "holding_moment": hold,
        "tipping_moment": tip,
        "allowable_moment": hold / k,
        "resultant_distance": arm,
        "eccentricity": b / 2.0 - arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Safety of a footing against overturning (JGJ 6)",
        version="1.0.0",
        summary="Overturning safety of a footing about its pressed edge from the vertical loads, the moment and the horizontal force, to JGJ 6-2011, 5.5.2.",
        keywords=(
            "footing overturning",
            "overturning moment",
            "stabilising moment",
            "tipping",
            "抗倾覆",
            "倾覆力矩",
            "稳定性",
            "JGJ 6",
        ),
        inputs=(
            positive("column_load", "Smallest vertical load of the column or wall.", "kN", "F"),
            positive("width", "Side of the base in the direction of tipping.", "m", "b"),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it, less buoyancy.",
                "kN",
                "G",
                "weight left out, on the safe side",
            ),
            zero("moment", "Moment that tips the footing.", "kN*m", "M", "no moment"),
            zero("horizontal_force", "Horizontal force that tips the footing.", "kN", "H", "no horizontal force"),
            zero(
                "force_height",
                "Height of this force above the underside of the footing.",
                "m",
                "h_H",
                "no horizontal force",
            ),
            positive(
                "column_distance",
                "Distance of the column from the edge about which the footing tips; the middle if left out.",
                "m",
                "x_F",
                False,
            ),
            positive(
                "required_safety",
                "Required safety: 1.5 to JGJ 6, 1.6 to GB 50007 for retaining walls, 1.5 to 2 to the Hong Kong code.",
                "1",
                "K_r",
                False,
                default=1.5,
                default_reason="JGJ 6-2011, 5.5.2",
            ),
        ),
        outputs=(
            Output("safety", "Safety against overturning.", "1", "K"),
            Output("utilization", "Required safety over present safety.", "1", "η"),
            Output("holding_moment", "Moment that holds the footing.", "kN*m", "M_r"),
            Output("tipping_moment", "Moment that tips it.", "kN*m", "M_c"),
            Output("allowable_moment", "Largest tipping moment with the required safety.", "kN*m", "M_max"),
            Output(
                "resultant_distance", "Distance of the resultant from the edge; negative outside the base.", "m", "a"
            ),
            Output("eccentricity", "Distance of the resultant from the middle.", "m", "e"),
        ),
        formulas=(
            "M_r = F·x_F + G·b/2",
            "M_c = M + H·h_H",
            "K = M_r/M_c, η = K_r/K, M_max = M_r/K_r",
            "a = (M_r − M_c)/(F + G), e = b/2 − a",
        ),
        assumptions=(
            "Loads are without partial factors.",
            "The footing turns about its edge.",
        ),
        limitations=(
            SCOPE,
            "On soil the real turning point lies inside the base. Check the soil pressure too.",
            "GB 50135 needs no overturning check for towers when at most 1/4 of the base lifts off and the soil pressure is within its limits.",
        ),
        sources=(
            jgj6("5.5.2", "Overturning safety 1.5."),
            gb50007("6.7.5, expression (6.7.5-6)", "Overturning safety 1.6 for gravity walls."),
            gb50135("7.2.3", "When the check is not needed."),
            hk_foundations("2.5.4", "Safety 1.5 against wind, 2 against other loads."),
        ),
        related=(
            "mechanical/C-1006",
            "mechanical/C-2401",
            "mechanical/C-2001",
            "mechanical/C-2009",
        ),
        formula=_formula,
    )
)
