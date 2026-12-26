"""mechanical/N-1214 — mechanical ventilation and infiltration added together."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LBNL_SUPERPOSITION

CALC_ID = "mechanical/N-1214"


def _formula(v, ctx):
    balanced, unbalanced = v["balanced_flow"], v["unbalanced_flow"]
    infiltration, efficiency = v["infiltration"], v["infiltration_efficiency"]
    total = balanced + math.sqrt(unbalanced**2 + infiltration**2)
    effective = balanced + math.sqrt(unbalanced**2 + (efficiency * infiltration) ** 2)
    mechanical = balanced + unbalanced
    if mechanical == 0.0:
        ctx.warn(
            "no_mechanical_air",
            "No fan runs, so the dwelling is left with infiltration alone, which the report says is not enough "
            "for a tight house.",
        )
    out = {
        "total_flow": total,
        "effective_flow": effective,
        "mechanical_flow": mechanical,
        "infiltration_share": (total - mechanical) / total if total > 0.0 else None,
    }
    required = v["required_flow"]
    if required is not None:
        out["margin"] = effective - required
        if out["margin"] < 0.0:
            ctx.warn("short_of_air", "The air that counts towards the requirement is less than the requirement.")
    volume = v["volume"]
    if volume is not None:
        out["total_rate"] = total * volume
        out["effective_rate"] = effective * volume
        if required is not None:
            out["required_rate"] = required * volume
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Whole house ventilation of a dwelling: mechanical air and infiltration added together (LBNL method)",
        version="1.0.0",
        summary=(
            "Air a dwelling really gets when a mechanical system runs while the envelope leaks, after the "
            "superposition of report LBNL-1419E: a balanced flow adds straight to the infiltration, an unbalanced "
            "flow adds to it in quadrature, and the infiltration counts towards the requirement only with its "
            "efficiency, which says how much of the year it is there when it is needed."
        ),
        keywords=(
            "whole house ventilation of a dwelling",
            "superposition of ventilation and infiltration",
            "infiltration credit",
            "balanced and unbalanced ventilation",
            "effective air change rate",
            "住宅全屋通风量",
            "机械通风与渗透叠加",
            "渗透折减",
            "平衡与非平衡通风",
            "有效换气次数",
        ),
        inputs=(
            Param(
                "balanced_flow",
                "Balanced mechanical air changes: a supply fan and an exhaust fan of the same flow, such as a heat recovery unit.",
                unit="1/h",
                symbol="N_b",
                hard_min=0.0,
                hard_max=20.0,
                default=0.0,
                default_reason="no balanced system",
            ),
            Param(
                "unbalanced_flow",
                "Unbalanced mechanical air changes: the larger of the supply and the exhaust where they differ, such as a single exhaust fan.",
                unit="1/h",
                symbol="N_u",
                hard_min=0.0,
                hard_max=20.0,
                default=0.0,
                default_reason="no unbalanced system",
            ),
            Param(
                "infiltration",
                "Yearly mean air changes from infiltration alone, with no fan running. Work it out with mechanical/N-3403 from the leakage of the house.",
                unit="1/h",
                symbol="N_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "infiltration_efficiency",
                "Share of the infiltration that counts towards the requirement. Table 2 of the report gives, with 0.2 air changes of balanced ventilation, about 0.9 over a year, 0.6 to 0.8 over a month, 0.55 to 0.75 over a week and 0.35 to 0.65 over a day, the lower values in the colder cities.",
                unit="1",
                symbol="ε_I",
                hard_min=0.0,
                hard_max=1.0,
                default=0.9,
                default_reason="a yearly mean, from table 2 of the report",
            ),
            Param(
                "required_flow",
                "Air changes the dwelling has to get. Leave it out not to compare.",
                unit="1/h",
                symbol="N_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the dwelling, to report the flows. Leave it out to work in air changes only.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("total_flow", "Air changes the dwelling really gets.", "1/h", "N_t"),
            Output(
                "effective_flow",
                "Air changes that count towards the requirement, with the infiltration taken at its efficiency.",
                "1/h",
                "N_e",
            ),
            Output("mechanical_flow", "Air changes from the fans alone.", "1/h", "N_m"),
            Output("infiltration_share", "Share of the air that comes in by infiltration.", "1", "x_i"),
            Output(
                "margin",
                "Effective air changes less the requirement. Below zero the dwelling is short of air.",
                "1/h",
                "N_d",
            ),
            Output("total_rate", "Air the dwelling really gets.", "m**3/h", "Q_t"),
            Output("effective_rate", "Air that counts towards the requirement.", "m**3/h", "Q_e"),
            Output("required_rate", "Air the dwelling has to get.", "m**3/h", "Q_r"),
        ),
        formulas=(
            "N_t = N_b + √(N_u² + N_i²)",
            "N_e = N_b + √(N_u² + ε_I²·N_i²)",
            "N_m = N_b + N_u",
            "Q = N·V",
        ),
        assumptions=(
            "The mechanical system runs all the time at the flow that is given.",
            ("The infiltration is the yearly mean of the model of the report, not the flow of a pressurisation test."),
            (
                "The house is one zone and the air in it is well mixed, which is what the efficiency of the report is "
                "worked out for."
            ),
        ),
        limitations=(
            (
                "The quadrature of the report is the simplest of several ways to add the flows. It holds for an "
                "unbalanced fan against wind and stack, not for a fan large enough to turn the whole envelope one "
                "way."
            ),
            (
                "The efficiency depends on the city, on the tightness of the house and on how long an exposure "
                "matters. The report gives it for six cities and four periods; a value for another place has to be "
                "worked out from its weather."
            ),
            (
                "The report is from 2008 and discusses the standard of 2007. A current edition of ASHRAE Standard "
                "62.2 may credit infiltration another way, and it was not read."
            ),
            (
                "This gives the air, not the air quality. The concentration of a pollutant follows from the sources "
                "as well; use mechanical/N-1204 or mechanical/N-1210 for it."
            ),
        ),
        sources=(LBNL_SUPERPOSITION,),
        related=(
            "mechanical/N-3403",
            "mechanical/N-3404",
            "mechanical/N-1204",
            "mechanical/N-1210",
        ),
        formula=_formula,
    )
)
