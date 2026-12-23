"""mechanical/D-3011 — temperature at which two crystal forms change places."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import TWO_FORMS, positive, scope_error

CALC_ID = "mechanical/D-3011"


def _line(v, form: str) -> tuple[float, float]:
    """Constants a and b of ln s = a + b/T."""
    t1, t2 = v[form + "_temperature_1"] + 273.15, v[form + "_temperature_2"] + 273.15
    if t1 == t2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two temperatures of one form must differ.",
            hint="Give two points of the solubility line of each form.",
        )
    s1, s2 = math.log(v[form + "_solubility_1"]), math.log(v[form + "_solubility_2"])
    b = (s2 - s1) / (1.0 / t2 - 1.0 / t1)
    return s1 - b / t1, b


def _formula(v, ctx):
    a1, b1 = _line(v, "first")
    a2, b2 = _line(v, "second")
    if abs(a1 - a2) < 1e-9 or abs(b1 - b2) < 1e-6:
        raise scope_error(CALC_ID, "the two solubility lines run side by side.", "Check the solubilities.")
    cross = (b2 - b1) / (a1 - a2)
    if not 150.0 <= cross <= 700.0:
        raise scope_error(
            CALC_ID,
            "the two solubility lines do not cross at a usual temperature.",
            "One form is then the stable one everywhere; the less soluble one.",
        )
    ends = [v[f + n] for f in ("first_temperature_", "second_temperature_") for n in ("1", "2")]
    if not min(ends) - 20.0 <= cross - 273.15 <= max(ends) + 20.0:
        ctx.warn("far_extrapolation", "The crossing lies more than 20 °C outside the measured points.")
    t = v["temperature"] + 273.15
    s1, s2 = math.exp(a1 + b1 / t), math.exp(a2 + b2 / t)
    return {
        "transition_temperature": cross - 273.15,
        "transition_solubility": math.exp(a1 + b1 / cross),
        "first_solubility": s1,
        "second_solubility": s2,
        "stable_form": 1 if s1 <= s2 else 2,
        "driving_ratio": max(s1, s2) / min(s1, s2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Transition temperature of a hydrate or polymorph",
        version="1.0.0",
        summary=(
            "Temperature at which two solid forms of a substance have the same solubility, from two solubility "
            "points of each, and which form is stable at the working temperature."
        ),
        keywords=(
            "hydrate transition temperature",
            "polymorph stability",
            "anhydrous or hydrate",
            "solubility curves cross",
            "enantiotropic",
            "水合物转变温度",
            "晶型稳定性",
            "多晶型",
            "无水盐",
            "溶解度曲线交点",
        ),
        inputs=(
            Param(
                "first_temperature_1",
                "Temperature of the first point of the first form.",
                unit="degC",
                symbol="t_a1",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            positive(
                "first_solubility_1",
                "Solubility of the first form there, counted without water of crystallization, kg per kg of water.",
                "1",
                "s_a1",
            ),
            Param(
                "first_temperature_2",
                "Temperature of the second point of the first form.",
                unit="degC",
                symbol="t_a2",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            positive(
                "first_solubility_2",
                "Solubility of the first form there, counted without water of crystallization, kg per kg of water.",
                "1",
                "s_a2",
            ),
            Param(
                "second_temperature_1",
                "Temperature of the first point of the second form.",
                unit="degC",
                symbol="t_b1",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            positive(
                "second_solubility_1",
                "Solubility of the second form there, counted without water of crystallization, kg per kg of water.",
                "1",
                "s_b1",
            ),
            Param(
                "second_temperature_2",
                "Temperature of the second point of the second form.",
                unit="degC",
                symbol="t_b2",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            positive(
                "second_solubility_2",
                "Solubility of the second form there, counted without water of crystallization, kg per kg of water.",
                "1",
                "s_b2",
            ),
            Param("temperature", "Working temperature.", unit="degC", symbol="t", hard_min=-50.0, hard_max=300.0),
        ),
        outputs=(
            Output(
                "transition_temperature", "Temperature at which both forms have the same solubility.", "degC", "t_x"
            ),
            Output("transition_solubility", "Solubility there, kg per kg of water.", "1", "s_x"),
            Output("first_solubility", "Solubility of the first form at the working temperature.", "1", "s_a"),
            Output("second_solubility", "Solubility of the second form at the working temperature.", "1", "s_b"),
            Output(
                "stable_form", "Stable form at the working temperature: 1 for the first, 2 for the second.", "1", "n_s"
            ),
            Output("driving_ratio", "Solubility of the unstable form over that of the stable one.", "1", "R_s"),
        ),
        formulas=(
            "ln s = A + B/T, T = t + 273.15, for each form",
            "B = (ln s_2 − ln s_1)/(1/T_2 − 1/T_1), A = ln s_1 − B/T_1",
            "t_x = (B_b − B_a)/(A_a − A_b) − 273.15, s_x = exp(A_a + B_a/T_x)",
            "n_s = 1 if s_a ≤ s_b, else 2",
            "R_s = max(s_a, s_b)/min(s_a, s_b)",
        ),
        assumptions=(
            ("The logarithm of each solubility is a straight line over the inverse of the absolute temperature."),
            ("The solubilities are counted as the same substance, for hydrates without their water."),
        ),
        limitations=(
            ("The unstable form can last for hours or months, so the solid at hand is not always the stable one."),
            (
                "Other solutes and solvents move the transition of a hydrate, because it depends on the activity "
                "of water."
            ),
        ),
        sources=(TWO_FORMS,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3005",
            "mechanical/D-3006",
        ),
        formula=_formula,
    )
)
