"""mechanical/R-5407 — Thick transfer slab and transfer box (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    jgj3,
    limit_depth,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5407"


def _formula(v, ctx):
    concrete, steel = CONCRETE[v["concrete"]], STEEL[v["steel"]][1]
    thick = v["thickness"]
    cover = v["bar_depth"]
    result = {}
    uses = []
    if v["kind"] == "thick_slab":
        if v["box_height"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: box_height is for a transfer box.", hint="Leave it out for a thick slab."
            )
        if cover >= thick / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: bar_depth is above half the thickness.",
                hint="It runs from the face to the middle of the bars.",
            )
        depth = thick - cover
        total = 0.006 * thick * 1000.0
        links = 0.45
        result |= {
            "least_bars": total,
            "least_bars_per_face": total / 2.0,
            "least_links": links,
            "next_floor_thickness": 150.0,
        }
        least = total / 2.0
        if v["moment"] is not None:
            ratio = v["moment"] * 1e6 / (concrete[0] * 1000.0 * depth**2)
            if ratio >= 0.5:
                raise CalcError(
                    "out_of_scope", f"{CALC_ID}: the slab is too thin for this moment.", hint="Make the slab thicker."
                )
            x = 1.0 - math.sqrt(1.0 - 2.0 * ratio)
            if x > limit_depth(v["concrete"], v["steel"]):
                raise CalcError(
                    "out_of_scope", f"{CALC_ID}: the pressed zone is above its limit.", hint="Make the slab thicker."
                )
            result["bending_bars"] = x * depth * 1000.0 * concrete[0] / steel
            least = max(least, result["bending_bars"])
        result["needed_bars"] = least
    else:
        if v["box_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a transfer box needs box_height.",
                hint="It is the whole height of the box, from the bottom of the lower slab to the top of the upper one.",
            )
        arm = v["box_height"] - thick
        if arm <= thick:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: box_height is too small for a box.",
                hint="Between the two slabs there must be room for the walls.",
            )
        if cover >= thick / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: bar_depth is above half the thickness.",
                hint="It runs from the face to the middle of the bars.",
            )
        uses.append(180.0 / thick)
        result["least_thickness"] = 180.0
        whole = (v["moment"] or 0.0) * 1e6 / arm
        local = (v["local_moment"] or 0.0) * 1e6
        result["slab_force"] = whole / 1000.0
        depth = thick - cover
        ratio = local / (concrete[0] * 1000.0 * depth**2)
        if ratio >= 0.5:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the slab is too thin for the local moment.", hint="Make the slab thicker."
            )
        bend = (1.0 - math.sqrt(1.0 - 2.0 * ratio)) * depth * 1000.0 * concrete[0] / steel
        result["bending_bars"] = whole / steel + 2.0 * bend
        result["compression_stress"] = whole / (1000.0 * thick)
        uses.append(result["compression_stress"] / concrete[0])
        least = result["bending_bars"]
        result["needed_bars"] = least
    if v["bars"] is not None:
        uses.append(least / v["bars"])
    if v["links"] is not None and "least_links" in result:
        uses.append(result["least_links"] / v["links"])
    if uses:
        result["utilization"] = 100.0 * max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("too_weak", "The thickness, the bars or the links do not meet the least values.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Thick transfer slab and transfer box (JGJ 3)",
        version="1.0.0",
        summary="Least bars, links and slab thickness of a thick transfer slab or of a box made of two slabs, and their share of the moment, to JGJ 3, 10.2.13 and 10.2.14.",
        keywords=(
            "transfer slab",
            "transfer plate",
            "thick slab",
            "transfer box",
            "tall building",
            "hidden beam",
            "JGJ 3",
            "转换厚板",
            "厚板转换",
            "箱形转换",
            "暗梁",
            "配筋率",
        ),
        inputs=(
            Param(
                "kind",
                "thick_slab: one thick slab. box: two slabs joined by walls in both directions.",
                kind="choice",
                choices=("thick_slab", "box"),
            ),
            CONCRETE_GRADE,
            BARS,
            positive("thickness", "Thickness of the thick slab, or of one slab of the box.", "mm", "h"),
            Param(
                "bar_depth",
                "From the face to the middle of the bars.",
                unit="mm",
                symbol="a_s",
                default=70.0,
                default_reason="cover and two layers of bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("box_height", "Whole height of the box.", "mm", "H_b", False),
            positive("moment", "Largest design moment per metre of the whole slab or box.", "kN*m/m", "m", False),
            positive(
                "local_moment",
                "Design moment per metre of one slab of the box between its walls.",
                "kN*m/m",
                "m_l",
                False,
            ),
            positive(
                "bars",
                "Bars that are there in one direction, per metre. Thick slab: at the pulled face. Box: both layers of the pulled slab.",
                "mm**2/m",
                "a_b",
                False,
            ),
            positive(
                "links",
                "Links of the hidden beams that are there: leg area over beam width times spacing.",
                "percent",
                "ρ_v",
                False,
            ),
        ),
        outputs=(
            Output(
                "least_bars", "Least bars of a thick slab in each direction, both faces together.", "mm**2/m", "a_min"
            ),
            Output("least_bars_per_face", "Half of them, for one face.", "mm**2/m", "a_f"),
            Output(
                "least_links",
                "Least links in the hidden beams: leg area over beam width times spacing.",
                "percent",
                "ρ_vmin",
            ),
            Output("next_floor_thickness", "Least thickness of the floors just above and below.", "mm", "h_n"),
            Output("least_thickness", "Least thickness of the slabs of a box.", "mm", "h_min"),
            Output("slab_force", "Pull in one slab of the box from the whole moment.", "kN/m", "n_t"),
            Output("compression_stress", "Pressure in the other slab of the box.", "MPa", "σ_c"),
            Output("bending_bars", "Bars from the moments.", "mm**2/m", "a_m"),
            Output("needed_bars", "Bars that are needed at the pulled face, or in the pulled slab.", "mm**2/m", "a_n"),
            Output("utilization", "The worst of the checks.", "percent", "η"),
        ),
        formulas=(
            "thick slab: a_min = 0.6 %·h, a_f = a_min/2",
            "hidden beams: ρ_vmin = 0.45 %, h_n = 150 mm",
            "thick slab: x = h_0·{1 − √[1 − 2·m/(f_c·h_0²)]}, h_0 = h − a_s, a_m = f_c·x/f_y, a_n = max(a_m, a_f)",
            "box: h_min = 180 mm, n_t = m/(H_b − h), σ_c = n_t/h",
            "box: a_m = n_t/f_y + 2·f_c·x_l/f_y, x_l from m_l like x",
        ),
        assumptions=(
            "In the box the two slabs carry the whole moment as a pair of forces at their middles. The walls carry the shear.",
            "The local moment may pull either face of a slab, so the page gives its bars to both layers.",
        ),
        limitations=(
            SCOPE_WALL,
            "The page does not find the moments. The code asks for a finite element model for thick slabs.",
            "The thickness also has to carry the shear and the punching of columns and walls. Use the pages for punching.",
            "The dividing walls of a box work as deep beams.",
            "The code allows thick transfer slabs only in some places and heights. Check that first.",
        ),
        sources=(
            jgj3("10.2.13 and 10.2.14", "Bars, links and thickness."),
            gb50010("6.2.10", "Bending."),
        ),
        related=(
            "mechanical/R-5404",
            "mechanical/R-3301",
            "mechanical/R-2801",
        ),
        formula=_formula,
    )
)
