"""mechanical/A-1009 — execution class (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, bad, choice, en1999, load, need, positive

CALC_ID = "mechanical/A-1009"

# table A.3; order: static, static welded, repeated, repeated welded
CLASSES = {"CC1": (1, 1, 1, 2), "CC2": (2, 2, 3, 3), "CC3": (3, 3, 3, 4)}


def _formula(v, ctx):
    group, service, welded = v["consequence_class"], v["service_category"], v["welded"] == "yes"
    found = CLASSES[group][(2 if service == "SC2" else 0) + (1 if welded else 0)]
    marked = group == "CC3" and found == 3
    if v["extreme"] == "yes":
        if not marked:
            raise bad(
                "The step up to class 4 is only foreseen for consequence class CC3.",
                "Set extreme to no, or choose CC3.",
            )
        found = 4
    elif marked:
        ctx.warn(
            "check_class_4", "Take class 4 for special structures and where a failure would have extreme consequences."
        )
    out = {"execution_class": float(found)}
    if v["load_effect"] is not None:
        if service == "SC2":
            raise bad(
                "This utilization grade is for static loads only.",
                "Leave out load_effect; EN 1999-1-3 gives the grade for fatigue.",
            )
        out["utilization_grade"] = v["load_effect"] / need(v, "resistance", "The utilization grade")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Execution class of aluminium structures (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Execution class EXC1 to EXC4 from the consequence class, the kind of loading and welding by "
            "annex A of Eurocode 9, with the utilization grade for the inspection of welds."
        ),
        keywords=(
            "execution class aluminium EXC1 EXC2 EXC3 EXC4",
            "aluminum structure EN 1090-3 execution class choice",
            "consequence class service category production category",
            "铝结构 执行等级 EXC",
            "EN 1999 附录 A 后果等级 使用类别",
        ),
        inputs=(
            choice(
                "consequence_class", "Consequence class of EN 1990: CC1 low, CC2 medium, CC3 high.", "CC1", "CC2", "CC3"
            ),
            choice(
                "service_category",
                "SC1 for mostly static loads, SC2 for repeated loads that need a fatigue check.",
                "SC1",
                "SC2",
            ),
            choice("welded", "yes if the part has welds.", "no", "yes"),
            choice(
                "extreme",
                "yes for special structures or extreme consequences of a failure.",
                "no",
                "yes",
                default="no",
                default_reason="The usual case.",
            ),
            load(
                "load_effect",
                "Characteristic effect of the static loads, for the utilization grade.",
                "kN",
                "E_k",
                required=False,
            ),
            positive("resistance", "Characteristic resistance to the same effect.", "kN", "R_k", required=False),
        ),
        outputs=(
            Output("execution_class", "Execution class, 1 to 4.", "1", "EXC"),
            Output("utilization_grade", "Characteristic load effect over characteristic resistance.", "1", "U_k"),
        ),
        formulas=(
            "CC1: SC1 class 1; SC2 class 1, welded 2",
            "CC2: SC1 class 2; SC2 class 3",
            "CC3: class 3; SC2 with welds class 4",
            "CC3 with extreme consequences: class 4",
            "U_k = E_k/R_k",
        ),
        assumptions=("Without any choice of class the code recommends class 2.",),
        limitations=(
            EN_NOTE,
            "Designer and owner choose the class together, and national rules can ask for more.",
            "The class can differ between the parts of one structure.",
            "For moments enter the two values with the same unit in mind; only their ratio is used.",
        ),
        sources=(en1999("Annex A, A.3 to A.6, tables A.1 to A.3", "Choice of the execution class."),),
        related=(
            "mechanical/A-1004",
            "mechanical/A-7006",
        ),
        formula=_formula,
    )
)
