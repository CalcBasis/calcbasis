"""mechanical/C-9605 — Righting a tilted building: how far to lower or to jack up (JGJ 123)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj123, not_negative, positive, zero

CALC_ID = "mechanical/C-9605"
SCOPE = "Follows JGJ 123-2012. GB 55021-2021 and GB 55003-2021 override it where they differ."


def _formula(v, ctx):
    now, aim = v["tilt"], v["target_tilt"]
    extra = v["overcorrection"]
    turn = now - aim + extra
    if now <= aim:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tilt of {now:.4g} is not above the target of {aim:.4g}.",
            hint="No correction is needed.",
        )
    width = v["building_width"]
    most = 1000.0 * turn * width
    result = {
        "largest_movement": most,
        "turn": turn,
        "lean_now": 1000.0 * now * v["building_height"],
        "lean_after": 1000.0 * (now - turn) * v["building_height"],
        "top_movement": 1000.0 * turn * v["building_height"],
    }
    if v["distance"] is not None:
        if v["distance"] > width * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: distance lies outside the building.",
                hint="It counts from the side that stays, up to building_width.",
            )
        result["movement_at_distance"] = 1000.0 * turn * v["distance"]
    if v["method"] == "lower":
        rate = v["lowering_rate"]
        if rate > 5.0 * (1.0 + 1e-9):
            ctx.warn("too_fast", "The standard limits the lowering to 5 mm a day.")
        result["duration"] = most / rate
    else:
        lift = most + v["even_lift"]
        result["largest_lift"] = lift
        if lift > 800.0 * (1.0 + 1e-9):
            ctx.warn("lift_too_high", f"The lift of {lift:.4g} mm is above the 800 mm of 7.3.2.")
        load, rated = v["support_load"], v["jack_rating"]
        if (load is None) != (rated is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the number of jacks needs support_load and jack_rating.",
                hint="Give both or none.",
            )
        if load is not None:
            work = 0.8 * rated
            count = max(math.ceil(2.0 * load / work - 1e-9), 1)
            if v["wall_length"] is not None:
                close = max(math.ceil(v["wall_length"] / 1.5 - 1e-9), 1)
                if close > count:
                    count = close
                    ctx.warn(
                        "spacing_governs", "The spacing of at most 1.5 m below masonry walls sets the number of jacks."
                    )
                result["jack_spacing"] = v["wall_length"] / count
            result |= {"jack_count": float(count), "jack_work_load": work, "load_per_jack": load / count}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Righting a tilted building: how far to lower or to jack up (JGJ 123)",
        version="1.0.0",
        summary="Movement of each side of a tilted building to bring it back, by lowering the high side or by jacking up the low side, the time for the lowering, and the number of jacks below a wall or a column, to JGJ 123-2012, chapter 7.",
        keywords=(
            "房子歪了扶正",
            "扶正要顶起多少",
            "leaning building upright",
            "tilted building",
            "leaning building",
            "righting",
            "jacking",
            "underexcavation",
            "settlement correction",
            "jack number",
            "existing building",
            "纠倾",
            "建筑物倾斜",
            "迫降纠倾",
            "顶升纠倾",
            "掏土",
            "千斤顶",
            "顶升点数",
            "顶升量",
            "JGJ 123",
        ),
        inputs=(
            Param(
                "method",
                "lower: the high side goes down, by taking soil away or by load. jack: the low side goes up on jacks.",
                kind="choice",
                choices=("lower", "jack"),
            ),
            positive("tilt", "Tilt now: lean over height, as a slope such as 0.008.", "1", "i_0"),
            not_negative(
                "target_tilt", "Tilt that may stay, as a slope. GB 50007, Table 5.3.4, has the limits.", "1", "i_t"
            ),
            zero(
                "overcorrection",
                "Slope to go beyond the target, when the soil will give way again later.",
                "1",
                "i_e",
                "no movement beyond the target",
            ),
            positive("building_width", "Width of the base in the direction of the tilt.", "m", "B"),
            positive("building_height", "Height of the building above the ground.", "m", "H_g"),
            positive("distance", "Distance of a point from the side that stays, for its movement.", "m", "x", False),
            positive(
                "lowering_rate",
                "Speed of the lowering at the side that moves most.",
                "mm/day",
                "v_s",
                default=5.0,
                default_reason="the upper limit of 7.2.2 gives the shortest time",
            ),
            zero(
                "even_lift",
                "Lift that the whole building gets on top, for jack.",
                "mm",
                "s_e",
                "the building only turns",
            ),
            positive("support_load", "Characteristic load of one wall or one column, for jack.", "kN", "Q", False),
            positive("jack_rating", "Rated force of one jack.", "kN", "N_r", False),
            positive("wall_length", "Length of the masonry wall, for the spacing of the jacks.", "m", "l_w", False),
        ),
        outputs=(
            Output("largest_movement", "Movement of the side that moves most, from the turn.", "mm", "s_m"),
            Output("movement_at_distance", "Movement at the point.", "mm", "s_x"),
            Output("turn", "Slope that is taken out.", "1", "Δi"),
            Output("lean_now", "Lean at the top now.", "mm", "u_0"),
            Output("lean_after", "Lean at the top after the work.", "mm", "u_1"),
            Output("top_movement", "Movement of the top to the side.", "mm", "u_m"),
            Output("duration", "Shortest time for the lowering.", "day", "T"),
            Output("largest_lift", "Largest lift with the even lift.", "mm", "s_j"),
            Output("jack_count", "Number of jacks below the wall or the column.", "1", "n"),
            Output("jack_work_load", "Working force of one jack.", "kN", "N_a"),
            Output("load_per_jack", "Load on one jack.", "kN", "Q_j"),
            Output("jack_spacing", "Spacing of the jacks.", "m", "a_j"),
        ),
        formulas=(
            "Δi = i_0 − i_t + i_e",
            "s_m = Δi·B, s_x = Δi·x",
            "u_0 = i_0·H_g, u_1 = (i_0 − Δi)·H_g, u_m = Δi·H_g",
            "T = s_m/v_s",
            "s_j = s_m + s_e",
            "N_a = 0.8·N_r, n ≥ 2.0·Q/N_a, n ≥ l_w/1.5 m",
            "Q_j = Q/n, a_j = l_w/n",
        ),
        assumptions=(
            "The building turns as one stiff body about the side that stays.",
            "The tilt is the same over the whole height and width.",
        ),
        limitations=(
            SCOPE,
            "Find the cause of the tilt first. Without a cure the building tilts again.",
            "Slow down near the end and stop early, since the soil goes on settling for a while (7.2.2).",
            "The jacks stand between two closed rings of concrete beams that need their own design (7.3.3, 7.3.4).",
            "Watch every corner with levels during the work. The method needs specialists.",
        ),
        sources=(jgj123("7.2.2 and 7.3.1 to 7.3.4", "Speed of lowering, highest lift, number and spacing of jacks."),),
        related=(
            "mechanical/C-3303",
            "mechanical/C-3301",
            "mechanical/C-9603",
        ),
        formula=_formula,
    )
)
