"""mechanical/R-9106 — Allowed crack width of a tank wall (EN 1992-3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    en1992,
)
from ._fire_en import (
    en1992_3,
    interpolate,
)

CALC_ID = "mechanical/R-9106"


def _formula(v, ctx):
    head, thick, grade = v["water_depth"], v["thickness"], v["tightness_class"]
    slope = 1000.0 * head / thick
    least = min(50.0, 0.2 * thick)
    pressed = v["pressed_depth"]
    if pressed > thick:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pressed zone is thicker than the wall.", hint="Check pressed_depth."
        )
    through = pressed < least * (1.0 - 1e-9)
    dry = 0.4 if v["exposure"] == "X0_XC1" else 0.3
    tight = interpolate(((5.0, 0.2), (35.0, 0.05)), slope)
    result = {"least_pressed_depth": least, "head_ratio": slope, "sealing_width": tight}
    if grade == "0" or not through:
        limit = dry
    elif grade == "1":
        limit = tight
    else:
        ctx.warn(
            "cracks_go_through",
            "Cracks can pass through the wall. Classes 2 and 3 do not allow that. Keep a pressed zone with prestress or a thicker wall, or use a liner or water bars.",
        )
        limit = None
    if grade == "3" and not through:
        ctx.warn("class_3", "Class 3 allows no leakage at all. It generally needs a liner or prestress as well.")
    if grade != "0" and through and v["strain_range"] is not None and v["strain_range"] >= 0.15 * (1.0 - 1e-9):
        ctx.warn(
            "no_healing",
            "The strain changes by 0.15 mm/m or more in service, so the cracks may not seal themselves. Any crack through the wall may then leak.",
        )
    if limit is not None:
        result["allowed_width"] = limit
        if v["crack_width"] is not None:
            result["utilization"] = 100.0 * v["crack_width"] / limit
            if v["crack_width"] > limit * (1.0 + 1e-9):
                ctx.warn("crack_too_wide", "The crack is wider than allowed. Use more or thinner bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Allowed crack width of a tank wall (EN 1992-3)",
        version="1.0.0",
        summary="Largest crack width and least depth of the pressed zone of a concrete wall that holds water, for the tightness classes 0 to 3 of EN 1992-3.",
        keywords=(
            "water tank",
            "tightness class",
            "crack width",
            "liquid retaining",
            "self-healing",
            "EN 1992-3",
            "Eurocode 2",
            "水池",
            "液密等级",
            "裂缝宽度限值",
            "受压区厚度",
            "自愈",
        ),
        inputs=(
            Param(
                "tightness_class",
                "0: some leakage is accepted. 1: a small amount, damp patches are accepted. 2: minimal, no stains. 3: no leakage.",
                kind="choice",
                choices=("0", "1", "2", "3"),
            ),
            positive("water_depth", "Depth of the water above the point of interest.", "m", "h_D"),
            positive("thickness", "Thickness of the wall.", "mm", "h"),
            zero(
                "pressed_depth",
                "Depth of the pressed zone of the cracked wall under the quasi-permanent load. 0 for a wall in tension.",
                "mm",
                "x",
                "cracks go through the wall",
            ),
            not_negative(
                "strain_range", "Change of the strain in service, from filling and emptying.", "mm/m", "Δε", False
            ),
            Param(
                "exposure",
                "Exposure class, for walls whose cracks do not go through.",
                kind="choice",
                choices=("X0_XC1", "other"),
                default="other",
                default_reason="a wet wall",
            ),
            not_negative(
                "crack_width",
                "Calculated crack width, to check it (mechanical/R-2509 or mechanical/R-9107).",
                "mm",
                "w_k",
                False,
            ),
        ),
        outputs=(
            Output(
                "allowed_width", "Largest crack width. Left out if cracks may not go through but do.", "mm", "w_lim"
            ),
            Output(
                "least_pressed_depth",
                "Least depth of the pressed zone that keeps cracks from going through.",
                "mm",
                "x_min",
            ),
            Output(
                "sealing_width", "Width up to which a crack through the wall is expected to seal itself.", "mm", "w_k1"
            ),
            Output("head_ratio", "Water depth over wall thickness.", "1", "ψ"),
            Output("utilization", "Crack width over its limit.", "percent", "η"),
        ),
        formulas=(
            "ψ = h_D/h",
            "w_k1 = 0.2 mm for ψ ≤ 5, 0.05 mm for ψ ≥ 35, linear between",
            "x_min = min(50 mm, 0.2·h)",
            "x < x_min: cracks go through. Class 1: w_lim = w_k1, classes 2 and 3: not allowed",
            "class 0, or x ≥ x_min: w_lim = 0.4 mm for X0 and XC1, else 0.3 mm (EN 1992-1-1)",
            "η = w_k/w_lim",
        ),
        assumptions=(
            "A narrow crack that carries water seals itself after some weeks if the strain changes by less than 0.15 mm/m.",
        ),
        limitations=(
            "Uses the values that EN 1992-3 and EN 1992-1-1 recommend. A National Annex may change them.",
            "For reinforced walls that hold water. Prestressed walls in wet or salty air have stricter limits.",
            "All concrete lets small amounts of liquid and gas through, also without cracks.",
        ),
        sources=(
            en1992_3("7.3.1, Table 7.105", "Tightness classes and limits."),
            en1992("7.3.1, Table 7.1N", "Limits for cracks that do not go through."),
        ),
        related=(
            "mechanical/R-2509",
            "mechanical/R-9107",
            "mechanical/R-9101",
            "mechanical/R-9102",
        ),
        formula=_formula,
    )
)
