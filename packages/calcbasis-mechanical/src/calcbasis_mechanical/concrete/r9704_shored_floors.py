"""mechanical/R-9704 — Floors that carry the shoring of the floors above (GB 50666)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    cube,
    statics,
)
from ._prestress import gb50666

CALC_ID = "mechanical/R-9704"


def _formula(v, ctx):
    span, member = v["span"], v["member"]
    if member == "cantilever":
        part = 100.0
    elif member == "slab":
        part = 50.0 if span <= 2.0 else 75.0 if span <= 8.0 else 100.0
    else:
        part = 75.0 if span <= 8.0 else 100.0
    levels = int(v["shored_levels"])
    own, form = v["floor_weight"], v["form_weight"]
    if own <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the floor has no weight.", hint="Enter floor_weight.")
    extra = form / own
    loads: list[float] = []  # each floor, as a multiple of its own weight, from the lowest up
    most, age, lift, last = 0.0, 0, 0.0, 0.0
    for top in range(1, 12 * levels):  # number of the floor that is cast
        if top > levels:
            for number in range(top - levels, top):
                loads[number - 1] += (1.0 + extra) / levels
            peak = max(loads)
            if peak > most * (1.0 + 1e-9):
                most, age = peak, top - loads.index(peak) - 1
            last = peak
        loads.append(0.0)
        if top >= levels:
            held = range(top - levels + 1, top + 1)
            foot = sum(1.0 + extra - loads[number - 1] for number in held)
            if top > levels:
                loads[top - levels - 1] -= foot
                lift = max(lift, foot)
            for number in held:
                loads[number - 1] += (foot - extra) / levels
    worst = most * own + v["work_load"]
    result = {
        "removal_strength": part / 100.0 * cube(v["concrete"]),
        "removal_share": part,
        "largest_ratio": most,
        "steady_ratio": last,
        "largest_floor_load": worst,
        "critical_age": float(age),
        "ground_shore_load": levels * (own + form) + v["work_load"],
    }
    if v["present_strength"] is not None:
        result["removal_utilization"] = 100.0 * result["removal_strength"] / v["present_strength"]
        if v["present_strength"] < result["removal_strength"] * (1.0 - 1e-9):
            ctx.warn("keep_the_form", "The concrete is too weak to take the form off.")
    if v["floor_capacity"] is not None:
        able = v["floor_capacity"] * v["strength_share"] / 100.0
        result["floor_utilization"] = 100.0 * worst / able
        if worst > able * (1.0 + 1e-9):
            ctx.warn(
                "floor_overloaded",
                "The young floor gets more load than it can carry. Use more shored levels, a slower cycle, or put reshores.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Floors that carry the shoring of the floors above (GB 50666)",
        version="1.0.0",
        summary="Follows the building cycle of a tall building with several levels of shores, gives the largest load that a young floor and the shores get, checks it against the strength the floor has then, and gives the strength needed to take the form off.",
        keywords=(
            "shoring",
            "reshoring",
            "construction load",
            "multistorey",
            "Grundy Kabaila",
            "early striking",
            "formwork removal",
            "拆模强度",
            "连续支模",
            "楼层间荷载传递",
            "模板支架拆除",
            "施工荷载",
            "GB 50666",
        ),
        inputs=(
            Param(
                "member",
                "Kind of member for the strength to take the form off. beam also stands for arches and shells.",
                kind="choice",
                choices=("slab", "beam", "cantilever"),
            ),
            positive("span", "Span of the member.", "m", "l"),
            CONCRETE_GRADE,
            positive(
                "present_strength",
                "Cube strength now, from cubes that were kept beside the member.",
                "MPa",
                "f_cu",
                False,
            ),
            Param(
                "shored_levels",
                "Levels of shores that stay in place when a new floor is cast.",
                whole=True,
                unit="1",
                symbol="m",
                hard_min=1,
                hard_max=6,
            ),
            positive("floor_weight", "Weight of one floor with its bars.", "kPa", "g"),
            not_negative("form_weight", "Weight of form and shores of one level.", "kPa", "g_f"),
            Param(
                "work_load",
                "Load of people and tools on the new floor, taken as if one floor carried it all.",
                unit="kPa",
                symbol="q_w",
                default=2.5,
                default_reason="least value of A.0.5",
                hard_min=0.0,
            ),
            positive(
                "floor_capacity",
                "Load with its own weight that the floor can carry at full strength, on the same level of safety as the loads here.",
                "kPa",
                "q_R",
                False,
            ),
            Param(
                "strength_share",
                "Part of the full strength that the floor has when it gets the largest load.",
                unit="percent",
                symbol="k_s",
                default=75.0,
                default_reason="about one week at 20 °C, check with cubes",
                hard_min=10.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("removal_strength", "Cube strength needed to take the form off.", "MPa", "f_min"),
            Output("removal_share", "The same as a part of the grade.", "percent", "k_r"),
            Output("removal_utilization", "Needed strength against the one now.", "percent", "η_r"),
            Output("largest_ratio", "Largest load of a floor over its own weight.", "1", "k_max"),
            Output("steady_ratio", "The same after many floors.", "1", "k_n"),
            Output("largest_floor_load", "Largest load of a floor.", "kPa", "q_max"),
            Output("critical_age", "Age of that floor, in floor cycles.", "1", "n_a"),
            Output("floor_utilization", "This load against the strength at that time.", "percent", "η_f"),
            Output(
                "ground_shore_load", "Load of the lowest shores while they still stand on the ground.", "kPa", "q_g"
            ),
        ),
        formulas=(
            "Slab: k_r = 50 % up to 2 m, 75 % up to 8 m, 100 % above; beam: 75 % up to 8 m, 100 % above; cantilever: 100 %",
            "f_min = k_r·f_cu,k",
            "New floor: each of the m floors below gets (g + g_f)/m more",
            "Lowest shores out: the floor below them loses their force P, the m floors above share P − g_f",
            "q_max = k_max·g + q_w, η_f = q_max/(k_s·q_R)",
            "q_g = m·(g + g_f) + q_w",
        ),
        assumptions=(
            "All floors that shores join have the same stiffness, and the shores do not get shorter. This is the simplified method of Grundy and Kabaila (1963).",
            "The ground does not give way. While the shores reach it, the floors carry nothing.",
            "The lowest shores are taken out just before the next floor is cast. No reshores are put in.",
        ),
        limitations=(
            "Follows GB 50666-2011. The clause 4.5.4 asks for the load share of the floors but gives no method.",
            "Real floors get stiffer with age and shores do shorten, so the true load differs by some ten percent. Allow for it.",
            "Prestressed members and early removal with posts that stay follow rules of their own.",
            "The cubes must have cured beside the member.",
        ),
        sources=(
            gb50666(
                "4.5.2 with Table 4.5.2, 4.5.4, A.0.5",
                "Strength to take the form off, shores over several floors and work load.",
            ),
            Source(
                title="P. Grundy and A. Kabaila, Construction loads on slabs with shored formwork in multistory buildings, ACI Journal Proceedings 60 (12)",
                publisher="American Concrete Institute",
                license_status="method_cited",
                year=1963,
                url="https://doi.org/10.14359/7911",
                note="Simplified method: floors of the same stiffness and stiff shores. Computed here step by step from equilibrium; the paper itself was not read.",
            ),
            statics,
        ),
        related=(
            "mechanical/R-9702",
            "mechanical/R-9701",
            "mechanical/R-1010",
        ),
        formula=_formula,
    )
)
