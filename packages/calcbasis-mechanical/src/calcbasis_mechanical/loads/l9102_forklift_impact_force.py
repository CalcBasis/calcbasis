"""mechanical/L-9102 — forklift impact force, EN 1991-1-7 4.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7
from ._gb_live_sources import en1991_1_1
from .l1215_en_forklift_load import FL

CALC_ID = "mechanical/L-9102"


def _formula(v, ctx):
    pair = (v["net_weight"], v["hoisting_load"])
    if v["forklift_class"] is not None:
        if pair != (None, None):
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: give forklift_class, or net_weight and hoisting_load, not both.",
                hint="Leave out forklift_class for a real truck.",
            )
        pair = FL[v["forklift_class"]][:2]
    elif None in pair:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give forklift_class, or both net_weight and hoisting_load.",
            hint="Classes FL1 to FL6 of EN 1991-1-1.",
        )
    weight = pair[0] + pair[1]
    return {"impact_force": 5.0 * weight, "application_height": 0.75, "loaded_weight": weight}


register(
    Calculation(
        id=CALC_ID,
        name="Forklift impact force on columns and racks (EN 1991-1-7)",
        version="1.0.0",
        summary="Equivalent static force of a loaded forklift truck that hits a column or wall, F = 5 W at 0.75 m above the floor, by EN 1991-1-7 4.4.",
        keywords=(
            "EN 1991-1-7",
            "forklift impact",
            "forklift collision",
            "warehouse column",
            "accidental action",
            "叉车撞击力",
            "仓库柱撞击",
            "欧标偶然作用",
        ),
        inputs=(
            Param(
                "forklift_class", "Class of EN 1991-1-1 Table 6.5.", kind="choice", choices=tuple(FL), required=False
            ),
            Param(
                "net_weight",
                "Net weight of the truck.",
                unit="kN",
                symbol="G_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hoisting_load", "Hoisting load.", unit="kN", symbol="Q_h", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("impact_force", "Equivalent static design force.", "kN", "F"),
            Output("application_height", "Height of the force above the floor.", "m", "h_F"),
            Output("loaded_weight", "Weight of the loaded truck.", "kN", "W"),
        ),
        formulas=(
            "W = G_n + Q_h",
            "F = 5 W",
        ),
        assumptions=("The force acts horizontally in any direction the truck can come from.",),
        limitations=(
            "The standard prefers a soft-impact design by Annex C (mechanical/L-9106) and notes that higher or lower values can be more appropriate.",
        ),
        sources=(
            en1991_1_7("4.4(1) Note", "F = 5 W at 0.75 m above floor level."),
            en1991_1_1("6.3.2.3, Table 6.5", "Net weight and hoisting load of classes FL1 to FL6."),
        ),
        related=(
            "mechanical/L-1215",
            "mechanical/L-9101",
            "mechanical/L-9106",
        ),
        formula=_formula,
    )
)
