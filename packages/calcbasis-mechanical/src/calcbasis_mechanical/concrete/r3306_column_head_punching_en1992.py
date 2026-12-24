"""mechanical/R-3306 — Punching of a slab with a column head (EN 1992-1-1)."""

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
    en_softening,
)

CALC_ID = "mechanical/R-3306"


def _formula(v, ctx):
    f, d, head, reach = v["concrete_strength"], v["effective_depth"], v["head_height"], v["head_reach"]
    c1, c2, round_column = v["column_length"], v["column_width"], v["column_shape"] == "circle"
    check_range("en1992", f, None, CALC_ID)
    if round_column != (c2 is None):
        raise CalcError(
            "invalid_value" if round_column else "missing_input",
            f"{CALC_ID}: a rectangle needs column_length and column_width, a circle only column_length as its diameter.",
            hint="Set column_shape to match the column.",
        )
    force = v["load_factor"] * v["shear"] * 1e3
    pressed = v["long_term_factor"] * f / v["concrete_factor"]

    def strength(depth, ratio):
        factor = min(1.0 + math.sqrt(200.0 / depth), 2.0)
        return max(
            0.18 / v["concrete_factor"] * factor * (min(ratio, 2.0) * f) ** (1.0 / 3.0),
            0.035 * factor**1.5 * math.sqrt(f),
        )

    small = reach < 2.0 * head * (1.0 - 1e-9)
    if round_column:
        radius = 2.0 * d + reach + 0.5 * c1
        outer = 2.0 * math.pi * radius
    elif small:
        short, long = sorted((c1 + 2.0 * reach, c2 + 2.0 * reach))
        radius = 2.0 * d + min(0.56 * math.sqrt(short * long), 0.69 * short)
        outer = 2.0 * math.pi * radius
    else:
        outer = 2.0 * (c1 + c2 + 4.0 * reach) + 4.0 * math.pi * d
        radius = outer / (2.0 * math.pi)
    stress, limit = force / (outer * d), strength(d, v["steel_ratio"])
    column = math.pi * c1 if round_column else 2.0 * (c1 + c2)
    face, most = force / (column * (d + head)), 0.4 * en_softening(f) * pressed
    result = {
        "outer_radius": radius,
        "outer_perimeter": outer,
        "outer_stress": stress,
        "outer_strength": limit,
        "outer_use": 100.0 * stress / limit,
        "face_stress": face,
        "face_limit": most,
        "face_use": 100.0 * face / most,
    }
    uses = [result["outer_use"], result["face_use"]]
    if not small:
        away = 2.0 * (d + head)
        inner = column + 2.0 * math.pi * away
        if away > reach:
            deep = d
        elif v["head_shape"] == "sloped":
            deep = d + head * (1.0 - away / reach)
        else:
            deep = d + head
        own = strength(deep, v["steel_ratio"] * d / deep)
        within = force / (inner * deep)
        result.update(
            {
                "inner_distance": away,
                "inner_perimeter": inner,
                "inner_depth": deep,
                "inner_stress": within,
                "inner_strength": own,
                "inner_use": 100.0 * within / own,
            }
        )
        uses.append(result["inner_use"])
    result["utilization"] = max(uses)
    if face > most * (1.0 + 1e-9):
        ctx.warn(
            "column_face",
            "The stress at the column face is too high, even with shear steel. Use a deeper head or a larger column.",
        )
    elif max(uses) > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "needs_shear_steel",
            "A control section is too weak without shear steel. Make the head wider or deeper, or add shear steel (mechanical/R-3305).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab with a column head (EN 1992-1-1)",
        version="1.0.0",
        summary="Punching of a slab on an inner column with an enlarged head or a drop panel: place of the control sections in the slab and in the head, and the stresses without shear steel, to EN 1992-1-1, 6.4.2 (8) to (11).",
        keywords=(
            "column head",
            "drop panel",
            "punching shear",
            "flat slab",
            "column capital",
            "control section",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "柱帽冲切",
            "托板",
            "无梁楼盖",
        ),
        inputs=(
            positive("shear", "Design force from the slab into the column.", "kN", "V_Ed"),
            Param(
                "column_shape",
                "Shape of the column. The head has the same shape.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual shape",
            ),
            positive("column_length", "First side of the column, or the diameter of a round column.", "mm", "c_1"),
            positive("column_width", "Second side of the column. Leave it out for a circle.", "mm", "c_2", False),
            positive(
                "head_reach",
                "Distance from the column face to the edge of the head, the same on all sides.",
                "mm",
                "l_H",
            ),
            positive("head_height", "Height of the head below the slab.", "mm", "h_H"),
            Param(
                "head_shape",
                "flat: the head has one height, like a drop panel. sloped: its height falls evenly to zero at its edge.",
                kind="choice",
                choices=("flat", "sloped"),
                default="flat",
                default_reason="a drop panel",
            ),
            positive("effective_depth", "Mean effective depth of the slab outside the head.", "mm", "d"),
            CYLINDER,
            Param(
                "steel_ratio",
                "Top bars over b·d of the slab, mean of both directions.",
                unit="percent",
                symbol="ρ_l",
                hard_min=0.0,
                hard_max=4.0,
                range_reason="more steel is not allowed outside laps",
            ),
            Param(
                "load_factor",
                "Factor for the moment from slab to column, from mechanical/C-4302.",
                unit="1",
                symbol="β",
                default=1.15,
                default_reason="inner column of a braced building with nearly equal spans",
                hard_min=1.0,
                hard_max=3.0,
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("utilization", "Largest use of all sections.", "percent", "η"),
            Output(
                "outer_radius",
                "Distance from the column axis to the control section in the slab. For a rectangle with a wide head: radius of a circle of the same length.",
                "mm",
                "r_ext",
            ),
            Output("outer_perimeter", "Length of this section.", "mm", "u_ext"),
            Output("outer_stress", "Shear stress there.", "MPa", "v_ext"),
            Output("outer_strength", "Strength without shear steel.", "MPa", "v_Rdc"),
            Output("outer_use", "Use of this section.", "percent", "η_e"),
            Output(
                "inner_distance", "Distance from the column face to the control section in the head.", "mm", "a_int"
            ),
            Output("inner_perimeter", "Length of this section.", "mm", "u_int"),
            Output("inner_depth", "Effective depth there.", "mm", "d_H"),
            Output("inner_stress", "Shear stress there.", "MPa", "v_int"),
            Output("inner_strength", "Strength without shear steel.", "MPa", "v_RdcH"),
            Output("inner_use", "Use of this section.", "percent", "η_i"),
            Output("face_stress", "Shear stress at the column face.", "MPa", "v_0"),
            Output("face_limit", "Its limit.", "MPa", "v_max"),
            Output("face_use", "Use at the column face.", "percent", "η_0"),
        ),
        formulas=(
            "Circle: r_ext = 2·d + l_H + 0.5·c_1, u_ext = 2·π·r_ext",
            "Rectangle with l_H < 2·h_H: r_ext = 2·d + min(0.56·√(l_1·l_2), 0.69·l_1), l_1 = c_1 + 2·l_H, l_2 = c_2 + 2·l_H, l_1 is the smaller",
            "Rectangle with l_H ≥ 2·h_H: u_ext = 2·(l_1 + l_2) + 4·π·d",
            "v_ext = β·V_Ed/(u_ext·d) ≤ v_Rdc = max[0.18/γ_c·k·(100·ρ_l·f_ck)^(1/3), 0.035·k^1.5·√f_ck], k = 1 + √(200/d) ≤ 2",
            "l_H ≥ 2·h_H: also a_int = 2·(d + h_H), u_int = u_0 + 2·π·a_int, v_int = β·V_Ed/(u_int·d_H) ≤ v_RdcH",
            "Flat head: d_H = d + h_H; sloped head: d_H = d + h_H·(1 − a_int/l_H); a_int > l_H: d_H = d",
            "v_0 = β·V_Ed/(u_0·(d + h_H)) ≤ v_max = 0.4·0.6·(1 − f_ck/250)·f_cd, u_0 = column perimeter",
        ),
        assumptions=(
            "The top bars run through over the head, so their share falls to ρ_l·d/d_H there.",
            "The whole force counts. The load within the control section may be taken off, on the safe side it is not.",
        ),
        limitations=(
            SCOPE_EN,
            "Inner columns only. The standard gives the inner section for round columns. For rectangles this calculation uses the usual perimeter at 2·(d + h_H).",
            "If the inner section falls outside the head, it is checked with the depth of the slab, on the safe side.",
            "The factors 0.18, 0.035 and 0.4 are the recommended values.",
            "Bottom bars must pass through the column (mechanical/R-3311).",
        ),
        sources=(
            en1992("6.4.2 (8) to (11), Figures 6.17 and 6.18", "Control sections with a column head."),
            en1992("6.4.3 to 6.4.5", "Stresses and strength."),
        ),
        related=(
            "mechanical/R-3304",
            "mechanical/R-3305",
            "mechanical/R-3209",
            "mechanical/C-4302",
        ),
        formula=_formula,
    )
)
