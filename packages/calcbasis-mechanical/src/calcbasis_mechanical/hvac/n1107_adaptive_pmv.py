"""mechanical/N-1107 — adaptive predicted mean vote of a free running building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import APMV_PAPER

CALC_ID = "mechanical/N-1107"


def _formula(v, ctx):
    pmv = v["pmv"]
    coefficient = v["coefficient"]
    if coefficient is None:
        warm = pmv >= 0.0
        education = v["building"] == "education"
        if v["climate"] == "cold":
            coefficient = (0.21 if education else 0.24) if warm else (-0.29 if education else -0.50)
        else:
            coefficient = (0.17 if education else 0.21) if warm else (-0.28 if education else -0.49)
    denominator = 1.0 + coefficient * pmv
    if denominator <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The coefficient and the vote make the denominator of the index zero or negative, which the model "
            "does not cover.",
            hint="Check the sign of the coefficient: it is positive for a warm vote and negative for a cool one.",
        )
    adaptive = pmv / denominator
    grade = 1 if abs(adaptive) <= 0.5 else (2 if abs(adaptive) <= 1.0 else 3)
    if grade == 3:
        ctx.warn(
            "outside_the_grades",
            "The adaptive vote is beyond one, which is outside the three grades of the standard.",
        )
    return {
        "adaptive_pmv": adaptive,
        "coefficient_used": coefficient,
        "shift": adaptive - pmv,
        "grade": float(grade),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adaptive predicted mean vote of a building without machine cooling or heating (GB/T 50785)",
        version="1.0.0",
        summary=(
            "Adaptive predicted mean vote of a room that is not cooled or heated by machine, as GB/T 50785 of "
            "China defines it: the predicted mean vote of Fanger is divided by one plus the adaptive coefficient "
            "times itself, which pulls a warm vote down and a cool vote up because people who live with the "
            "weather accept more of it, and the result is read against the three grades of that standard."
        ),
        keywords=(
            "adaptive predicted mean vote",
            "adaptive coefficient",
            "free running building comfort",
            "thermal comfort grade of a naturally ventilated room",
            "non artificial cold and heat source",
            "预计适应性平均热感觉指数",
            "自适应系数",
            "非人工冷热源",
            "热舒适等级",
            "自然通风房间热舒适",
        ),
        inputs=(
            Param(
                "pmv",
                "Predicted mean vote of Fanger for the room, which mechanical/N-1101 works out.",
                unit="1",
                symbol="PMV",
                hard_min=-3.0,
                hard_max=3.0,
            ),
            Param(
                "coefficient",
                "Adaptive coefficient of the room. Leave it out to take it from the climate zone and the kind of building below.",
                unit="1",
                symbol="λ",
                hard_min=-2.0,
                hard_max=2.0,
                required=False,
            ),
            Param(
                "climate",
                "Climate zone the building stands in. The first covers the severe cold and the cold zones, the second the hot summer and cold winter zone, the hot summer and warm winter zone and the mild zone.",
                kind="choice",
                choices=["cold", "warm"],
                default="cold",
                default_reason="the severe cold and cold zones",
            ),
            Param(
                "building",
                "Kind of building. The coefficients of education buildings are smaller than those of dwellings, shops, hotels and offices.",
                kind="choice",
                choices=["general", "education"],
                default="general",
                default_reason="dwellings, shops, hotels and offices",
            ),
        ),
        outputs=(
            Output("adaptive_pmv", "Adaptive predicted mean vote of the room.", "1", "aPMV"),
            Output("coefficient_used", "Adaptive coefficient the result was worked out with.", "1", "λ_u"),
            Output("shift", "Adaptive vote less the vote of Fanger, which is what the adaptation is worth.", "1", "Δ"),
            Output("grade", "Grade of GB/T 50785 the room reaches: 1 within ±0.5, 2 within ±1, 3 beyond it.", "1", "G"),
        ),
        formulas=(
            "aPMV = PMV/(1 + λ·PMV)",
            "severe cold and cold zones: λ = 0.24 for a warm vote, −0.50 for a cool vote",
            "education there 0.21 and −0.29; other zones 0.21/−0.49, education 0.17/−0.28",
            "Δ = aPMV − PMV",
        ),
        assumptions=(
            "The room is not cooled or heated by machine, which is the case the standard writes the index for.",
            (
                "The people in it can open a window, change their clothing and move about, which is what the "
                "adaptation of the index stands for."
            ),
            (
                "The vote of Fanger is worked out for the same hour with the measured air temperature, radiant "
                "temperature, air speed and humidity."
            ),
        ),
        limitations=(
            (
                "The coefficients are the ones GB/T 50785-2012 gives for China. The standard itself was not read; "
                "they are quoted here from the paper in the sources, which also shows that a fit to a worldwide "
                "database gives other values."
            ),
            (
                "The index is for a building without machine cooling or heating. A room with a working air "
                "conditioning system is judged by the vote of Fanger itself."
            ),
            ("The index says nothing about the local discomfort of a draught, a cold floor or a radiant asymmetry."),
            "The grades are those of GB/T 50785; another standard draws its lines elsewhere.",
            (
                "A vote of zero gives an adaptive vote of zero whatever the coefficient is, so the index moves "
                "nothing at neutral."
            ),
        ),
        sources=(APMV_PAPER,),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1102",
            "mechanical/N-1104",
            "mechanical/N-1106",
        ),
        formula=_formula,
    )
)
