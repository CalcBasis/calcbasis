"""mechanical/R-6407 — Smallest bend of a bar (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-6407"


def _formula(v, ctx):
    f, bar = v["concrete_strength"], v["bar_diameter"]
    check_range("en1992", f, None, CALC_ID)
    weld = v["weld"]
    if weld == "none":
        least = 4.0 * bar if bar <= 16.0 * (1.0 + 1e-9) else 7.0 * bar
    elif weld == "outside_bend":
        least = 5.0 * bar
    else:
        least = 20.0 * bar
    given = (v["bar_spacing"], v["face_cover"])
    sides = [
        item
        for item in (None if given[0] is None else given[0] / 2.0, None if given[1] is None else given[1] + bar / 2.0)
        if item is not None
    ]
    if not sides:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give bar_spacing, face_cover or both.",
            hint="Bars inside a member need bar_spacing, a bar next to a side face needs face_cover.",
        )
    if given[0] is not None and given[0] < bar:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: bar_spacing is below bar_diameter.", hint="It goes from centre to centre."
        )
    room = min(sides)
    force = v["bar_stress"] * math.pi * bar**2 / 4.0
    design = v["long_term_factor"] * min(f, 55.0) / v["concrete_factor"]
    crush = force * (1.0 / room + 1.0 / (2.0 * bar)) / design
    free = v["short_tail"] == "yes" or (v["at_edge"] == "no" and v["cross_bar"] == "yes")
    needed = least if free else max(least, crush)
    result = {
        "mandrel": needed,
        "bar_limit": least,
        "concrete_limit": crush,
        "concrete_counts": 0.0 if free else 1.0,
        "mandrel_ratio": needed / bar,
        "bar_force": force / 1e3,
        "half_spacing": room,
    }
    own = v["mandrel_given"]
    if own is not None:
        result["utilization"] = 100.0 * needed / own
        if own < needed * (1.0 - 1e-9):
            ctx.warn(
                "bend_too_tight",
                "The bend is tighter than allowed. Use a larger mandrel, thinner bars or a larger spacing.",
            )
        stress_limit = (
            min(own * design / (1.0 / room + 1.0 / (2.0 * bar)) / (math.pi * bar**2 / 4.0), v["bar_stress"])
            if not free
            else v["bar_stress"]
        )
        result["stress_limit"] = stress_limit
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest bend of a bar (EN 1992-1-1)",
        version="1.0.0",
        summary="Smallest mandrel diameter of a bent bar so that neither the bar nor the concrete inside the bend is damaged, to EN 1992-1-1, 8.3.",
        keywords=(
            "mandrel diameter",
            "bend radius",
            "bent bar",
            "concrete crushing in bend",
            "hook",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "弯弧内径",
            "弯钩",
            "钢筋弯曲",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the bar.", "mm", "φ"),
            Param(
                "bar_stress",
                "Design stress of the bar at the start of the bend.",
                unit="MPa",
                symbol="σ_sd",
                default=434.7826,
                default_reason="B500 bars at full strength, 500/1.15",
                hard_min=0.0,
                hard_max=600.0,
            ),
            positive(
                "bar_spacing",
                "Distance between the centres of bent bars next to each other, across the plane of the bend.",
                "mm",
                "s",
                False,
            ),
            positive(
                "face_cover",
                "For a bar next to a side face: clear cover to this face, across the plane of the bend.",
                "mm",
                "c_1",
                False,
            ),
            CYLINDER,
            Param(
                "weld",
                "none: no welds. outside_bend: bent after welding, the welds are at least 3 diameters from the bend. near_bend: welds closer to the bend or within it.",
                kind="choice",
                choices=("none", "outside_bend", "near_bend"),
                default="none",
                default_reason="plain bent bars",
            ),
            Param(
                "short_tail",
                "yes: the bar needs at most 5 diameters past the end of the bend for its anchorage.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            Param(
                "at_edge",
                "yes: the plane of the bend lies close to a concrete face.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="on the safe side",
            ),
            Param(
                "cross_bar",
                "yes: a cross bar at least as thick as this bar lies inside the bend.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            positive("mandrel_given", "Mandrel diameter that you plan, for a check.", "mm", "D_g", False),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("mandrel", "Smallest mandrel diameter.", "mm", "D_min"),
            Output("mandrel_ratio", "The same over the bar diameter.", "1", "D_φ"),
            Output("bar_limit", "Smallest one for the bar itself.", "mm", "D_s"),
            Output("concrete_limit", "Smallest one for the concrete inside the bend.", "mm", "D_c"),
            Output("concrete_counts", "1 if the check of the concrete is needed, else 0.", "1", "k_c"),
            Output("bar_force", "Force of the bar at the start of the bend.", "kN", "F_bt"),
            Output("half_spacing", "Half of the spacing, or the cover plus half a bar.", "mm", "a_b"),
            Output("utilization", "Smallest over planned mandrel diameter.", "percent", "η"),
            Output(
                "stress_limit",
                "Largest bar stress that the planned bend allows, not above the given stress.",
                "MPa",
                "σ_lim",
            ),
        ),
        formulas=(
            "D_s = 4·φ up to 16 mm, 7·φ above; bent after welding: 5·φ, or 20·φ with welds near the bend",
            "F_bt = σ_sd·π·φ²/4, a_b = min(s/2, c_1 + φ/2)",
            "D_c = F_bt·(1/a_b + 1/(2·φ))/f_cd, f_cd = α_cc·min(f_ck, 55)/γ_c",
            "D_min = max(D_s, D_c), or D_s if the concrete needs no check",
            "The concrete needs no check if the tail past the bend is at most 5·φ, or if the bend is not at a face and has a cross bar of at least φ inside",
            "σ_lim = D_g·f_cd/[(1/a_b + 1/(2·φ))·π·φ²/4]",
        ),
        assumptions=("Single bars. For bars in contact use the force and size of the group.",),
        limitations=(
            SCOPE_EN,
            "The values 4·φ and 7·φ are the recommended ones. A National Annex may change them.",
            "The cover from the side of the bend itself is another question: this check is for the pressure inside the bend.",
            "With welding in the curved zone to EN ISO 17660 the standard allows 5·φ instead of 20·φ.",
        ),
        sources=(en1992("8.3, Table 8.1N and Expression (8.1)", "Mandrel diameters."),),
        related=(
            "mechanical/R-6401",
            "mechanical/C-1412",
            "mechanical/R-2907",
            "mechanical/R-6402",
        ),
        formula=_formula,
    )
)
