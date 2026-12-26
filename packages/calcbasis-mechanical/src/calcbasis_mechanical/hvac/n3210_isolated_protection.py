"""mechanical/N-3210 — how long a shut air defence work holds out."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RFJ_013_ISOLATION

CALC_ID = "mechanical/N-3210"


_GRADES = {"a": (0.015, 8.0), "b": (0.020, 6.0), "c": (0.025, 3.0), "d": (0.030, 2.0)}


def _formula(v, ctx):
    grade = v["grade"]
    if grade == "given":
        allowed = v["allowed_concentration"]
        if allowed is None:
            raise CalcError(
                "missing_input",
                'The grade is given as "given", so the carbon dioxide that is allowed has to be given too.',
                hint="Give allowed_concentration, or pick one of the four grades.",
            )
        required = None
    else:
        allowed, required = _GRADES[grade]
    initial = v["initial_concentration"]
    if initial >= allowed:
        raise CalcError(
            "out_of_scope",
            "The carbon dioxide at the start is already at or above what is allowed, so the work cannot be shut.",
            hint="Give more fresh air before the work is shut, or check the two concentrations.",
        )
    headroom = allowed - initial
    production = v["occupants"] * v["breath_rate"] / 1000.0
    time = v["volume"] * headroom / production
    out = {
        "time": time,
        "allowed": allowed,
        "headroom": headroom,
        "production": production,
        "volume_per_person": v["volume"] / v["occupants"],
    }
    if required is not None:
        out["required_time"] = required
        out["margin"] = time - required
        out["meets_grade"] = 1.0 if time >= required else 0.0
        if time < required:
            ctx.warn(
                "below_grade",
                "The work holds out for less than the time its chemical defence grade asks for.",
            )
    if out["volume_per_person"] < 1.5:
        ctx.warn(
            "crowded",
            "Each person has less than 1.5 m³ of the clean zone, which is tighter than a shelter is built for.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Isolated protection time of a civil air defence work from the carbon dioxide the people breathe out "
            "(RFJ 013)"
        ),
        version="1.0.0",
        summary=(
            "Time a civil air defence work can stay shut off from the outside before the carbon dioxide in its "
            "clean zone reaches the level its chemical defence grade allows, after clause 4.1.4 of RFJ 013: the "
            "volume of the clean zone times the room there is between the level at the start and the level that "
            "is allowed, divided by what the people breathe out, with the time the grade asks for to check it "
            "against."
        ),
        keywords=(
            "isolated protection time",
            "civil air defence work",
            "carbon dioxide build up",
            "sheltered people",
            "chemical defence grade",
            "隔绝防护时间",
            "人防工程",
            "二氧化碳浓度",
            "掩蔽人员",
            "防化等级",
        ),
        inputs=(
            Param(
                "volume",
                "Volume of the clean zone of the work.",
                unit="m**3",
                symbol="V_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param("occupants", "People in the work in all.", symbol="N", hard_min=1.0, hard_max=100000.0, whole=True),
            Param(
                "grade",
                "Chemical defence grade of the work, which sets the carbon dioxide that is allowed and the time that is asked for. Table 4.1.1 gives grade 甲 1.5 % and 8 h, 乙 2.0 % and 6 h, 丙 2.5 % and 3 h, 丁 3.0 % and 2 h. Take the choice given to set the level yourself.",
                kind="choice",
                choices=["a", "b", "c", "d", "given"],
                default="a",
                default_reason="grade 甲",
            ),
            Param(
                "allowed_concentration",
                "Carbon dioxide that is allowed, by volume, where the grade is set by hand. Between 0 and 1, or in percent with the unit %.",
                symbol="C",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "initial_concentration",
                "Carbon dioxide in the work when it is shut, by volume. Table 4.1.4 gives it by the fresh air each person had before: 0.11 to 0.13 % with 25 to 30 m³/(p·h), 0.13 to 0.15 % with 20 to 25, 0.15 to 0.18 % with 15 to 20, 0.18 to 0.25 % with 10 to 15, 0.25 to 0.34 % with 7 to 10, 0.34 to 0.45 % with 5 to 7, 0.45 to 0.72 % with 3 to 5, 0.72 to 1.05 % with 2 to 3.",
                symbol="C_0",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0025,
                default_reason="0.25 %, which belongs to 7 to 10 m³/(p·h) of fresh air",
            ),
            Param(
                "breath_rate",
                "Carbon dioxide one person breathes out in an hour. The clause gives 20 L for sheltered people and 25 L for people at work.",
                unit="L/h",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=20.0,
                default_reason="sheltered people",
            ),
        ),
        outputs=(
            Output("time", "Time the work can stay shut.", "h", "T"),
            Output("required_time", "Time the grade asks for.", "h", "T_r"),
            Output("margin", "How much longer the work holds out than the grade asks.", "h", "T_m"),
            Output("allowed", "Carbon dioxide that is allowed, by volume.", "1", "C_a"),
            Output(
                "headroom",
                "Room there is between the level at the start and the level that is allowed, by volume.",
                "1",
                "ΔC",
            ),
            Output("production", "Carbon dioxide the people breathe out in an hour.", "m**3/h", "q"),
            Output("volume_per_person", "Volume of the clean zone each person has.", "m**3", "v"),
            Output("meets_grade", "1 when the work holds out as long as its grade asks, 0 when it does not.", "1", "k"),
        ),
        formulas=(
            "T = 1000·V_0·(C − C_0)/(N·C_1), with C and C_0 as fractions",
            "q = N·C_1/1000",
            "v = V_0/N",
        ),
        assumptions=(
            "Nobody comes in or goes out while the work is shut, and no air leaks in or out.",
            "The air in the clean zone is well mixed, so everybody breathes the same air.",
            "Each person breathes out the same amount all the time.",
            "The carbon dioxide is neither taken out by a scrubber nor taken up by the walls.",
        ),
        limitations=(
            (
                "The clause prints the factor 1000 and its explanation says to put the concentrations in as "
                "percentages. The two do not agree: with percentages the factor of the balance is 10, with fractions "
                "it is 1000. This calculation takes the concentrations as fractions, which is the mass balance and "
                "the factor the clause prints."
            ),
            (
                "Carbon dioxide is what sets the time here. Oxygen, carbon monoxide and heat may become the limit "
                "first in a crowded work, and table 4.1.1 sets those too."
            ),
            (
                "The volume is the volume of air in the clean zone, not the room the work encloses. Take the plant, "
                "the stores and the furniture off."
            ),
            (
                "The time from the clause is a check of the work as it is built. The grade of the work sets what it "
                "has to reach."
            ),
        ),
        sources=(RFJ_013_ISOLATION,),
        related=(
            "mechanical/N-3211",
            "mechanical/N-1201",
            "mechanical/N-1203",
            "mechanical/N-3003",
        ),
        formula=_formula,
    )
)
