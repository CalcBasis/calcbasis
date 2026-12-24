"""mechanical/C-9202 — Grade of collapsible loess and thickness to treat (GB 50025)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50025, gb55003, positive
from ._loess import LAYERS, REGION, WATER, grade, remaining, study, thickness_for

CALC_ID = "mechanical/C-9202"
SCOPE = "Follows GB 50025-2018. Test the soil on site; the coefficients change with depth and place."


def _formula(v, ctx):
    found = study(v, CALC_ID)
    level = grade(found["total"], found["own"])
    own, pieces, bottom = found["self_weight"], found["pieces"], found["collapsible_bottom"]
    large = bottom >= 20.0
    depth = v["compression_depth"]
    kind = v["building_class"]
    limit = reduced = None
    if kind != "c" and not own and depth is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this class needs compression_depth here.",
            hint="Depth of the compressed ground below the base (6.1.7).",
        )
    if kind == "a":
        need = bottom if own else min(bottom, depth)
        if large and own and need > 25.0:
            reduced = 25.0
    elif kind == "b":
        if not own:
            need = 2.0 / 3.0 * depth
        elif large:
            deep = found["self_weight_bottom"]
            need = deep + 2.0 / 3.0 * max(bottom - deep, 0.0)
            if need > 20.0:
                reduced = 20.0
        else:
            limit = 150.0
            need = max(2.0 / 3.0 * bottom, thickness_for(pieces, limit))
    elif level == 0:
        need = 0.0
    elif v["building"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: class c needs building.",
            hint="low_single_storey is below 6 m high with length over height below 2.5.",
        )
    elif v["building"] == "low_single_storey":
        rarely = v["wetting_unlikely"] == "yes"
        need = (0.0, 2.0 if own else 1.0, 2.0 if rarely else 2.5, 3.0 if rarely else 3.5)[level - 1]
    elif level == 1:
        need = 1.0
    elif level == 2 and not own:
        need = 2.0
    else:
        least, limit, cap = {2: (2.5, 200.0, 6.0), 3: (3.0, 200.0, 7.0), 4: (4.0, 200.0, 8.0)}[level]
        if large and level > 2:
            least, limit, cap = (4.0, 300.0, 10.0) if level == 3 else (5.0, 300.0, 12.0)
        need = max(least, thickness_for(pieces, limit))
        if need > cap:
            reduced = cap
    need = min(need, bottom)
    result = {
        "grade": float(level),
        "self_weight_collapse": found["own"],
        "total_collapse": found["total"],
        "treated_thickness": need,
        "collapse_left": remaining(pieces, need),
        "collapsible_depth": bottom,
    }
    if reduced is not None:
        result["reduced_thickness"] = reduced
        ctx.warn(
            "may_be_reduced",
            f"The standard allows {reduced:.4g} m instead of {need:.4g} m, but only with better protection against water.",
        )
    if need > 0.0:
        result["full_extension"] = max(need / 2.0, 2.0)
        result["reduced_extension"] = min(result["full_extension"], 6.0 if large else 5.0 if own else 4.0)
        if not own and v["base_width"] is not None:
            result["local_extension"] = max(v["base_width"] / 4.0, 0.5)
    if not own and kind != "a" and need > 0.0 and need < bottom and v["building"] != "low_single_storey":
        ctx.warn("check_start_pressure", "The loess that stays untreated must not start to collapse below 100 kPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Grade of collapsible loess and thickness to treat (GB 50025)",
        version="1.0.0",
        summary="Grade of collapse of a loess ground, the least thickness of ground to treat below the base for building classes A, B and C, and how far to treat beyond the foundation, to GB 50025-2018, 4.4.6 and 6.1.1 to 6.1.6.",
        keywords=(
            "loess",
            "collapsible soil",
            "collapse grade",
            "ground treatment thickness",
            "remaining collapse",
            "building class",
            "GB 50025",
            "湿陷等级",
            "湿陷性黄土地基",
            "地基处理厚度",
            "剩余湿陷量",
            "甲类建筑",
            "乙类建筑",
            "丙类建筑",
            "大厚度湿陷性黄土",
            "整片处理",
            "外放宽度",
        ),
        inputs=(
            LAYERS,
            REGION,
            positive(
                "base_depth",
                "Depth of the base below the level where the layers start.",
                "m",
                "d_b",
                default=1.5,
                default_reason="the standard uses 1.5 m when the depth is not known yet (4.4.4)",
            ),
            WATER,
            Param(
                "building_class",
                "Class of the building by GB 50025: a very important or tall, b important, c normal.",
                kind="choice",
                choices=("a", "b", "c"),
            ),
            Param(
                "building",
                "Class c only. low_single_storey: height below 6 m and length over height below 2.5.",
                kind="choice",
                choices=("low_single_storey", "other"),
                required=False,
            ),
            Param(
                "wetting_unlikely",
                "yes: water is unlikely to reach the ground. Only for low single-storey buildings.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            positive(
                "compression_depth",
                "Depth of the compressed ground below the base (6.1.7). Needed for classes a and b at a site without self-weight collapse.",
                "m",
                "z_n",
                False,
            ),
            positive(
                "base_width", "Width of the foundation, for treatment below single foundations only.", "m", "b", False
            ),
        ),
        outputs=(
            Output("grade", "Grade of collapse, 1 to 4. 0 means up to 50 mm.", "1", "G_s"),
            Output("self_weight_collapse", "Collapse under the weight of the soil.", "mm", "Δ_zs"),
            Output("total_collapse", "Collapse of the ground below the base.", "mm", "Δ_s"),
            Output("treated_thickness", "Thickness to treat below the base.", "m", "t_z"),
            Output("collapse_left", "Collapse of the loess that stays untreated.", "mm", "Δ_r"),
            Output("collapsible_depth", "Depth of the lowest layer that collapses, from the base.", "m", "z_s"),
            Output(
                "reduced_thickness",
                "Smaller thickness that is allowed with better protection against water.",
                "m",
                "t_r",
            ),
            Output(
                "full_extension", "Treatment beyond the outer foundations when the whole plan is treated.", "m", "a_f"
            ),
            Output("reduced_extension", "Smallest allowed value of this when there is no room.", "m", "a_r"),
            Output("local_extension", "Treatment beyond each side of a single foundation.", "m", "a_l"),
        ),
        formulas=(
            "G_s from Δ_s in steps of 50, 100, 300 and 700 mm and Δ_zs in steps of 70 and 350 mm (Table 4.4.6)",
            "class a: t_z = z_s, without self-weight collapse min(z_s, z_n)",
            "class b: t_z = 2/3·z_n without self-weight collapse, else 2/3·z_s and Δ_r ≤ 150 mm",
            "class c: t_z from Table 6.1.5, from grade 2 on with a limit for Δ_r at self-weight sites",
            "Δ_r = Σ(α·β·δ_si·h_i) below t_z",
            "a_f = max(t_z/2, 2 m), a_l = max(b/4, 0.5 m)",
        ),
        assumptions=(
            "Between 300 and 700 mm with Δ_zs from 70 to 350 mm the grade is 3 only when Δ_s > 600 mm and Δ_zs > 300 mm, else 2.",
            "Loess of 20 m or more below the base counts as very thick.",
            "For very thick loess and class b all soil down to the lowest layer with self-weight collapse is treated, and two thirds of the rest, on the safe side without a look at the start pressure.",
        ),
        limitations=(
            SCOPE,
            "For class a without self-weight collapse a smaller thickness is allowed where the total pressure stays below the start pressure of the collapse. This check is not part of the calculation.",
            "Clause 6.1.1 was replaced by GB 55003-2021 in 2022, which sets the same aim. Read it for class a buildings.",
            "Classes b and c also need the measures for water and structure of chapter 5.",
            "Check the soil below the treated layer with C-2105 and the compression depth of 6.1.7.",
        ),
        sources=(
            gb50025("4.4.6, 6.1.1 to 6.1.6", "Grade of collapse, thickness and extent of the treatment."),
            gb55003("4.3.2", "Mandatory rule on the treatment of collapsible loess."),
        ),
        related=(
            "mechanical/C-9201",
            "mechanical/C-9301",
            "mechanical/C-9311",
            "mechanical/C-2105",
        ),
        formula=_formula,
    )
)
