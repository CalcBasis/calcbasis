"""mechanical/L-1004 — seismic protection category and design standard, GB 55002-2021 2.3 and GB 50223-2008 3.0."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb55002

CALC_ID = "mechanical/L-1004"


def _formula(v, ctx):
    category, intensity = v["category"], int(v["intensity"])
    site_one = v["site_class"] == "I"
    raised = intensity + 1
    measures = {"special": raised, "key": raised, "standard": intensity, "moderate": intensity}[category]
    if measures == 10:
        measures = 9
        ctx.warn("above_nine", "Measures must be stricter than those of intensity 9; agree them case by case.")
    details = measures
    if site_one:
        details = (
            intensity
            if category in ("special", "key")
            else max(6, intensity - 1)
            if category == "standard"
            else intensity
        )
    if category == "moderate" and intensity > 6:
        ctx.warn(
            "may_be_lowered", "Measures may be somewhat below those of the local intensity, but not at intensity 6."
        )
    if category == "special":
        ctx.warn(
            "site_study",
            "Actions come from the approved seismic safety evaluation and must exceed the local intensity.",
        )
    if category in ("special", "key") and v["bridge"] == "no" and site_one:
        ctx.warn("details_only", "The relief on site class I holds only for the construction details.")
    out = {
        "measures_intensity": float(measures),
        "details_intensity": float(details),
        "action_intensity": float(intensity),
    }
    if v["bridge"] == "yes":
        out["bridge_importance_factor"] = {"special": 2.0, "key": 1.7, "standard": 1.3, "moderate": 1.0}[category]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic protection category and design standard in China (GB 55002)",
        version="1.0.0",
        summary="Intensity to use for the seismic measures, the construction details and the earthquake actions of a building or municipal structure from its protection category (A to D, 甲乙丙丁) to GB 55002-2021.",
        keywords=(
            "GB 55002",
            "GB 50223",
            "seismic protection category",
            "fortification category",
            "category A B C D",
            "seismic measures intensity",
            "抗震设防类别",
            "甲类乙类丙类丁类",
            "重点设防类",
            "抗震措施烈度",
            "抗震构造措施",
        ),
        inputs=(
            Param(
                "category",
                "Protection category: special (甲), key (乙), standard (丙) or moderate (丁).",
                kind="choice",
                choices=("special", "key", "standard", "moderate"),
            ),
            Param("intensity", "Local seismic protection intensity.", symbol="I_0", whole=True, hard_min=6, hard_max=9),
            Param(
                "site_class",
                "Whether the site is class I (rock or hard soil).",
                kind="choice",
                choices=("I", "other"),
                default="other",
                default_reason="No relief for the details.",
            ),
            Param(
                "bridge",
                "Whether it is an urban bridge, which gets an importance factor for frequent earthquakes.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Building or other structure.",
            ),
        ),
        outputs=(
            Output("measures_intensity", "Intensity for the seismic measures.", "1", "I_m"),
            Output("details_intensity", "Intensity for the construction details.", "1", "I_d"),
            Output("action_intensity", "Intensity for the earthquake actions.", "1", "I_a"),
            Output("bridge_importance_factor", "Least importance factor of an urban bridge.", "1", "γ_I"),
        ),
        formulas=(
            "Measures: I_m = I_0 + 1 for special and key, stricter than 9 at I_0 = 9; I_m = I_0 for standard and moderate",
            "Details on site class I: I_d = I_0 for special and key, max(6, I_0 − 1) for standard; otherwise I_d = I_m",
            "Actions: I_a = I_0; for special from the approved safety evaluation, above I_0",
            "Urban bridges: importance factor at least 2.0, 1.7, 1.3, 1.0",
        ),
        assumptions=(
            "The category itself comes from the consequences of damage: special for major public safety or serious secondary disasters, key for lifelines and places with many people, moderate for few people and no secondary disaster, standard for the rest.",
        ),
        limitations=(
            "The lists of building types in GB 50223-2008 give the category and are not included.",
            "At a design acceleration of 0.15 g or 0.30 g on soft sites other rules can raise the details.",
            "For the moderate category the local intensity is given; how far the measures may go down is a matter of judgement.",
        ),
        sources=(
            gb55002(
                "2.3.1, 2.3.2", "Four protection categories and the standard of measures, details and actions for each."
            ),
        ),
        related=(
            "mechanical/L-8002",
            "mechanical/L-8003",
            "mechanical/L-8101",
        ),
        formula=_formula,
    )
)
