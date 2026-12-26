"""mechanical/N-3209 — air of a group of fume cupboards."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-3209"


def _formula(v, ctx):
    rows = v["hoods"]
    flows = [3600.0 * r["opening"] * r["face_velocity"] for r in rows]
    full = sum(flows)
    least = sum(f * r["turndown"] for f, r in zip(flows, rows, strict=False))
    diversified = v["diversity"] * full
    out = {
        "design_exhaust": full,
        "diversified": diversified,
        "turndown_exhaust": least,
        "largest": max(flows),
        "count": float(len(rows)),
        "makeup": v["makeup_share"] * diversified,
    }
    room = None
    if v["room_area"] is not None:
        volume = v["room_area"] * v["room_height"]
        room = v["minimum_changes"] * volume
        out["volume"] = volume
        out["room_minimum"] = room
        out["design_changes"] = diversified / volume
    floor = max(least, room) if room is not None else least
    out["minimum"] = floor
    if floor > 0.0:
        out["range"] = diversified / floor
        if diversified / floor > 10.0:
            ctx.warn("wide_range", "The plant has to turn down by more than ten to one. Few fans and few boxes can.")
    if diversified < out["largest"]:
        ctx.warn("below_largest", "With this diversity the plant is smaller than one single cupboard at full flow.")
    if room is not None and room > diversified:
        ctx.warn("room_decides", "The air changes of the room ask for more than the cupboards do.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Group of fume cupboards: air at full use, at diversity and at the turndown of the valves",
        version="1.0.0",
        summary=(
            "Air that a laboratory needs for its fume cupboards: each cupboard at its face velocity, the whole "
            "group when not all of them are open at once, the least air the variable volume boxes let through and "
            "the air changes of the room."
        ),
        keywords=(
            "fume hood exhaust air",
            "fume cupboard face velocity",
            "diversity factor laboratory",
            "variable air volume fume hood",
            "laboratory air changes",
            "make-up air laboratory",
            "通风柜排风量",
            "面风速",
            "同时使用系数",
            "变风量通风柜",
            "实验室换气次数",
            "补风量",
        ),
        inputs=(
            Param(
                "hoods",
                "The fume cupboards of the laboratory.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "opening",
                        "Area of the sash opening when it is at its working height.",
                        unit="m**2",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "face_velocity",
                        "Face velocity over that opening. 0.5 m/s is the usual value, 0.3 m/s for a low flow cupboard.",
                        unit="m/s",
                        symbol="v_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "turndown",
                        "Least air the variable volume box lets through, over the air at the full sash.",
                        symbol="f_i",
                        hard_min=0.0,
                        hard_max=1.0,
                        default=0.3,
                        default_reason="a usual variable volume box",
                    ),
                ),
            ),
            Param(
                "diversity",
                "Share of the cupboards that are open at the same time. 1.0 for a teaching laboratory where all of them are used in the same hour, 0.5 to 0.7 for a research one.",
                symbol="D",
                hard_min=0.1,
                hard_max=1.0,
                default=1.0,
                default_reason="every cupboard is taken as open",
            ),
            Param(
                "room_area",
                "Floor area of the laboratory.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "room_height",
                "Height of the laboratory, for its volume.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=3.0,
                default_reason="a usual laboratory",
            ),
            Param(
                "minimum_changes",
                "Air changes an hour that the room must have even when every sash is shut.",
                unit="1/h",
                symbol="n_min",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=6.0,
                default_reason="a usual least value for a laboratory in use",
            ),
            Param(
                "makeup_share",
                "Make-up air over the exhaust, so that the laboratory stays below the corridor.",
                symbol="f_m",
                hard_min=0.5,
                hard_max=1.0,
                default=0.9,
                default_reason="the laboratory is kept a little below the rooms around it",
            ),
        ),
        outputs=(
            Output("design_exhaust", "Exhaust at full use: every cupboard at its face velocity.", "m**3/h", "L_f"),
            Output("diversified", "Exhaust with the diversity factor, which the plant is sized for.", "m**3/h", "L_d"),
            Output("turndown_exhaust", "Exhaust when every box is at its least flow.", "m**3/h", "L_t"),
            Output("room_minimum", "Exhaust that the least air changes of the room ask for.", "m**3/h", "L_r"),
            Output("minimum", "Least exhaust the system must hold: the larger of the two.", "m**3/h", "L_min"),
            Output("range", "Ratio of the exhaust the plant is sized for to the least one.", "1", "R"),
            Output("makeup", "Make-up air at the sizing point.", "m**3/h", "L_m"),
            Output("largest", "Exhaust of the largest single cupboard.", "m**3/h", "L_1"),
            Output("count", "Number of cupboards.", "1", "N"),
            Output("design_changes", "Air changes an hour at the sizing point.", "1/h", "n_d"),
            Output("volume", "Volume of the laboratory.", "m**3", "V"),
        ),
        formulas=(
            "L_i = 3600·A_i·v_i",
            "L_f = Σ L_i, L_d = D·L_f",
            "L_t = Σ f_i·L_i, L_r = n_min·A·h",
            "L_min = max(L_t, L_r), R = L_d/L_min",
            "L_m = f_m·L_d",
        ),
        assumptions=(
            "Each cupboard draws the air its own face velocity asks for over its own sash opening.",
            ("The diversity factor says how many of the cupboards are open at once, not how far each sash is open."),
            "The room needs its least air changes even when every sash is shut.",
        ),
        limitations=(
            (
                "The diversity factor is a judgement about how the laboratory is used. Where the work is not known, "
                "every cupboard should be taken as open."
            ),
            (
                "The face velocity is only a part of how well a cupboard holds its fumes. A draught in front of it, a "
                "person walking past or a bad position in the room undoes a velocity that looks right on paper."
            ),
            "Cupboards with a bypass, and ones with an auxiliary air supply, do not follow the sash this way.",
            (
                "The exhaust of other equipment, of cabinets and of the room itself is not in here. Add it to the "
                "least flow."
            ),
        ),
        sources=(
            own(
                "Air of a group of fume cupboards",
                "Each cupboard is its sash area times its face velocity; the group is their sum with a diversity factor; the room keeps its least air changes. All of it follows from the definitions. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-3103",
            "mechanical/N-3001",
            "mechanical/N-3112",
            "mechanical/N-5010",
            "mechanical/N-3303",
        ),
        formula=_formula,
    )
)
