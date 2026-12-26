"""mechanical/Z-5301 — roller spacing and load per roller of a roller conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ROLLER_CODE, ROLLERS, G, scope_error

CALC_ID = "mechanical/Z-5301"


PITCHES = (37.5, 50.0, 75.0, 100.0, 150.0, 200.0)


def _formula(v, ctx):
    length, pitch = v["load_length"], v["pitch"]
    rating, diameter, longest, listed = ROLLERS.get(v["roller"], (None, 0.0, None, PITCHES))
    limit = length / 3.0
    if pitch is None:
        fitting = [p for p in listed if diameter < p <= limit * (1.0 + 1e-9)]
        if not fitting:
            raise scope_error(CALC_ID, "no recommended pitch is short enough for this load.", "Use a belt or wheels.")
        pitch = float(max(fitting))
    if pitch <= diameter:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rollers would touch.", hint="The pitch must exceed the diameter."
        )
    below = math.floor(length / pitch * (1.0 + 1e-9))
    if below < 1:
        raise scope_error(
            CALC_ID, "the load is shorter than the pitch and falls between the rollers.", "Reduce the pitch."
        )
    if below < 3:
        ctx.warn("under_three_rollers", "Fewer than three rollers stay under the load: it may rock or get stuck.")
    load = v["load_mass"] / (v["bearing_share"] * below)
    out = {
        "largest_pitch": limit,
        "pitch_used": pitch,
        "rollers_below": float(below),
        "roller_load": load,
        "roller_force": load * G,
    }
    if rating is not None:
        out["rating"], out["utilisation"] = rating, load / rating
        if load > rating:
            ctx.warn("overloaded", "The load of one roller exceeds the rating of the code.")
        if v["roller_length"] is not None and v["roller_length"] > longest:
            ctx.warn("roller_too_long", f"The code gives this rating up to a length of {longest:g} mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roller spacing and load per roller of a roller conveyor",
        version="1.0.0",
        summary="Largest pitch that keeps three rollers under a load, the recommended pitch below it, the load per roller and its share of the rating of a standard steel roller.",
        keywords=(
            "roller conveyor pitch",
            "roller spacing",
            "load per roller",
            "roller rating",
            "three rollers under the load",
            "辊距",
            "滚筒间距",
            "单辊载荷",
            "辊子承载力",
            "滚筒线",
        ),
        inputs=(
            Param(
                "load_length",
                "Length of the shortest load along the conveyor.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("load_mass", "Mass of the load.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pitch",
                "Pitch of the rollers; left out, the largest recommended pitch that fits.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roller",
                "Steel roller of the code by outer diameter in mm; light means the lower of the two ratings of this diameter.",
                kind="choice",
                required=False,
                choices=("25", "38", "50", "57_light", "57", "63.5", "76_light", "76"),
            ),
            Param(
                "roller_length",
                "Length of the roller, for a check.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_share",
                "Share of the rollers under the load that really carry it. A stiff base on uneven rollers rests on fewer of them.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="even load, as in the code",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("largest_pitch", "Largest pitch that always keeps three rollers under the load.", "mm", "p_max"),
            Output("pitch_used", "Pitch used for the load.", "mm", "p_u"),
            Output("rollers_below", "Rollers that are always under the load.", "1", "n"),
            Output("roller_load", "Load of one roller.", "kg", "m_1"),
            Output("roller_force", "The same as a force.", "N", "F_1"),
            Output("rating", "Rating of the roller in the code.", "kg", "m_r"),
            Output("utilisation", "Load of one roller over its rating.", "1", "u"),
        ),
        formulas=(
            "p_max = l/3, n = ⌊l/p_u⌋",
            "m_1 = m/(φ·n), F_1 = m_1·g, u = m_1/m_r",
        ),
        assumptions=("The base is flat and rigid and lies on the rollers over at least two thirds of their length.",),
        limitations=(
            "Soft cartons need a shorter pitch, even with three rollers below.",
            "Where loads are set down or dropped, the rollers need extra strength.",
            "Ratings are those of the code for steel rollers without drive; the maker of the roller has the last word.",
        ),
        sources=(ROLLER_CODE,),
        related=(
            "mechanical/Z-5303",
            "mechanical/Z-5304",
            "mechanical/Z-5311",
        ),
        formula=_formula,
    )
)
