"""mechanical/R-1503 — Ties against progressive collapse (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    BAR_STRENGTH,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-1503"


def _formula(v, ctx):
    fy = v["yield_strength"]
    check_range("en1992", 30.0, fy, CALC_ID)
    rim = max(10.0 * v["end_span"], 70.0)
    line = max(20.0 * (v["left_span"] + v["right_span"]) / 2.0, 70.0)
    column = min(20.0 * v["facade_length"], 150.0)
    result = {
        "edge_force": rim,
        "edge_steel": rim * 1e3 / fy,
        "floor_force": 20.0,
        "floor_steel": 20.0 * 1e3 / fy,
        "line_force": line,
        "line_steel": line * 1e3 / fy,
        "column_force": column,
        "column_steel": column * 1e3 / fy,
        "wall_force": 20.0,
    }
    if v["floor_load"] is not None:
        if v["loaded_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: floor_load needs loaded_area.",
                hint="Give the floor area that one column carries at one level.",
            )
        down = v["floor_load"] * v["loaded_area"]
        result.update({"vertical_force": down, "vertical_steel": down * 1e3 / fy})
    elif v["loaded_area"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: loaded_area needs floor_load.",
            hint="Give the load of the accidental design case.",
        )
    if v["storeys"] >= 5 and v["floor_load"] is None:
        ctx.warn(
            "vertical_ties_missing",
            "Panel buildings of 5 storeys or more also need vertical ties. Give floor_load and loaded_area.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ties against progressive collapse (EN 1992-1-1)",
        version="1.0.0",
        summary="Tie forces around the edge, across the floor, at edge columns and down the columns, with the steel for them, to EN 1992-1-1, 9.10.",
        keywords=(
            "tying system",
            "peripheral tie",
            "internal tie",
            "column tie",
            "vertical tie",
            "progressive collapse",
            "robustness",
            "EN 1992",
            "Eurocode 2",
            "拉结力",
            "抗连续倒塌",
            "周边拉结",
            "竖向拉结",
        ),
        inputs=(
            positive("end_span", "Length of the end span along the edge of the floor.", "m", "l_i"),
            positive("left_span", "Span of the floor slab on one side of an inner beam line.", "m", "l_1"),
            positive("right_span", "Span of the floor slab on the other side.", "m", "l_2"),
            positive("facade_length", "Length of the facade that one edge column holds.", "m", "l_f"),
            BAR_STRENGTH,
            Param("storeys", "Number of storeys.", whole=True, unit="1", symbol="n", hard_min=1),
            positive(
                "floor_load",
                "Load of one floor in the accidental design case, for vertical ties.",
                "kN/m**2",
                "p",
                False,
            ),
            positive("loaded_area", "Floor area that the column or wall carries at one level.", "m**2", "A_f", False),
        ),
        outputs=(
            Output("edge_force", "Force of the tie around the edge of each floor.", "kN", "F_per"),
            Output("edge_steel", "Steel for it.", "mm**2", "A_per"),
            Output(
                "floor_force",
                "Force of the ties across the floor per metre of width, in both directions.",
                "kN/m",
                "f_int",
            ),
            Output("floor_steel", "Steel for it per metre.", "mm**2/m", "a_int"),
            Output("line_force", "Force of the tie if it is grouped on an inner beam line.", "kN", "F_line"),
            Output("line_steel", "Steel for it.", "mm**2", "A_line"),
            Output("column_force", "Force that ties one edge column to the floor.", "kN", "F_col"),
            Output("column_steel", "Steel for it.", "mm**2", "A_col"),
            Output("wall_force", "Force that ties an edge wall to the floor, per metre.", "kN/m", "f_fac"),
            Output("vertical_force", "Force of the vertical tie in one column or wall.", "kN", "F_v"),
            Output("vertical_steel", "Steel for it.", "mm**2", "A_v"),
        ),
        formulas=(
            "F_per = max(10 kN/m·l_i, 70 kN)",
            "f_int = 20 kN/m, f_fac = 20 kN/m",
            "F_line = max[20 kN/m·(l_1 + l_2)/2, 70 kN]",
            "F_col = min(20 kN/m·l_f, 150 kN)",
            "F_v = p·A_f",
            "A = F/f_yk for each tie, for example A_per = F_per/f_yk",
        ),
        assumptions=(
            "The bars of the ties may work at their characteristic strength.",
            "Bars that are there for other reasons count for the ties too.",
        ),
        limitations=(
            SCOPE_EN,
            "A National Annex may ask for other tie forces, and it then replaces these values.",
            "The ties are a minimum. They do not add to the steel that the normal design needs.",
            "The tie around the edge lies within 1.2 m of the edge. All ties run through without a break and are anchored at their ends.",
            "A corner column is tied in both directions.",
        ),
        sources=(en1992("9.10", "Tying systems."),),
        related=("mechanical/R-5501",),
        formula=_formula,
    )
)
