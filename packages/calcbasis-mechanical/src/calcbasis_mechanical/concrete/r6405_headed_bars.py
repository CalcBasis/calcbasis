"""mechanical/R-6405 — Anchorage of headed bars (JGJ 256)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    cube,
    gb50010,
)
from .r6403_seismic_anchorage import QUAKE_FACTOR

CALC_ID = "mechanical/R-6405"
SHARES = {"general": 0.4, "column_top": 0.5, "deep_beam_support": 0.45}
# lowest concrete grades of 4.1.1 and 4.2.1
LOWEST = {"HRB400": 30.0, "HRB500": 35.0}

jgj256 = _read(
    "JGJ 256-2011, Technical specification for application of headed bars",
    _MOHURD,
    2011,
    _LIBRARY + "838dc8133c.html",
)


def _formula(v, ctx):
    d, steel, use = v["bar_diameter"], v["steel"], v["use"]
    cover = v["cover"]
    grade = cube(v["concrete"])
    lowest = LOWEST[steel]
    area = math.pi * d**2 / 4.0
    if d > 40.0:
        ctx.warn("thick_bar", "Bars above 40 mm with a partial head need tests (3.1.2).")
    if use == "full_head":
        times, beside, gap = 9.0, 3.0 * d, 5.0 * d
        result = {}
    else:
        times, beside, gap = 4.5, 1.5 * d, 1.5 * d
        fy = STEEL[steel][1]
        basic = 0.14 * fy / min(CONCRETE[v["concrete"]][1], CONCRETE["C60"][1]) * d
        quake = QUAKE_FACTOR[v["seismic_grade"]]
        if use == "beam_support":
            if v["seismic_grade"] != "none":
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the rule for the end support of a beam is for loads without earthquakes.",
                    hint="Use general for a frame joint.",
                )
            share = None
            needed = (6.0 if steel == "HRB400" else 7.0) * d
        elif use == "static_low":
            if v["seismic_grade"] != "none":
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the shorter length is only for bars whose force does not change its sign.",
                    hint="Use general.",
                )
            share, beside, lowest = 0.3, 2.0 * d, lowest + 5.0
            needed = share * basic
        else:
            share = SHARES[use]
            needed = share * quake * basic
        result = {
            "needed_length": needed,
            "basic_length": basic,
            "seismic_basic": quake * basic,
            "tie_spacing": min(5.0 * d, 100.0),
            "tie_diameter": 0.25 * d,
        }
        if cover <= 5.0 * d:
            ctx.warn(
                "cross_bars",
                "The anchorage needs at least three stirrups. The first one lies less than one bar diameter from the head (4.1.1).",
            )
        if v["length"] is not None:
            result["utilization"] = 100.0 * needed / v["length"]
            if v["length"] < needed * (1.0 - 1e-9):
                ctx.warn("too_short", "The bar is not long enough in the concrete.")
    if grade < lowest:
        ctx.warn("concrete_too_weak", f"This anchorage needs concrete of at least C{lowest:.0f}.")
    if cover < beside * (1.0 - 1e-9):
        ctx.warn("small_cover", f"The cover of the bar should be at least {beside:.4g} mm.")
    if v["clear_spacing"] is not None and v["clear_spacing"] < gap * (1.0 - 1e-9):
        ctx.warn("bars_too_close", f"The clear distance of the bars should be at least {gap:.4g} mm.")
    bearing = times * area
    result.update(
        {
            "bearing_area": bearing,
            "head_diameter": math.sqrt(4.0 * (bearing + area) / math.pi),
            "head_thickness": d,
            "least_cover": beside,
            "least_spacing": gap,
        }
    )
    if v["head_diameter_given"] is not None:
        given = math.pi * v["head_diameter_given"] ** 2 / 4.0 - area
        if given < bearing * (1.0 - 1e-9):
            ctx.warn("small_head", "The head is too small for this kind of anchorage.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage of headed bars (JGJ 256)",
        version="1.0.0",
        summary="Embedded length of a bar with an anchor head, the smallest head, and the rules for cover, cross bars and concrete grade, to JGJ 256.",
        keywords=(
            "headed bar",
            "anchor head",
            "anchorage length",
            "beam-column joint",
            "bearing area",
            "mechanical anchorage",
            "锚固板",
            "钢筋锚固板",
            "锚固长度",
            "部分锚固板",
            "全锚固板",
            "框架节点",
            "JGJ 256",
        ),
        inputs=(
            Param(
                "use",
                "general: partial head, frame joints and other places. column_top: bars of an inner column in the top joint. static_low: partial head, force without change of sign, thicker cover and better concrete. beam_support: bottom bars at the end support of a simple beam with a large shear force. deep_beam_support: bottom bars of a deep beam at its end support. full_head: the head takes the whole force.",
                kind="choice",
                choices=("general", "column_top", "static_low", "beam_support", "deep_beam_support", "full_head"),
            ),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            Param("steel", "Grade of the ribbed bar.", kind="choice", choices=("HRB400", "HRB500")),
            CONCRETE_GRADE,
            Param(
                "seismic_grade",
                "Seismic grade of the member, none without earthquakes.",
                kind="choice",
                choices=("none", "one", "two", "three", "four"),
                default="none",
                default_reason="no earthquake",
            ),
            positive("cover", "Cover of the bar along the anchorage.", "mm", "c"),
            positive("clear_spacing", "Clear distance to the next bar.", "mm", "s_n", False),
            positive(
                "length",
                "Length in the concrete up to the bearing face of the head, for the check.",
                "mm",
                "l_g",
                False,
            ),
            positive("head_diameter_given", "Diameter of a round head, for the check.", "mm", "D_g", False),
        ),
        outputs=(
            Output("needed_length", "Smallest length in the concrete.", "mm", "l_ah"),
            Output("utilization", "Needed length over the given length.", "percent", "η"),
            Output("basic_length", "Basic anchorage length of GB/T 50010.", "mm", "l_ab"),
            Output("seismic_basic", "Basic length with the factor for earthquakes.", "mm", "l_abE"),
            Output("bearing_area", "Smallest bearing area of the head, without the bar.", "mm**2", "A_b"),
            Output("head_diameter", "Diameter of a round head with this area.", "mm", "D_h"),
            Output("head_thickness", "Smallest thickness of the head.", "mm", "t_h"),
            Output("least_cover", "Smallest cover of the bar.", "mm", "c_min"),
            Output("least_spacing", "Smallest clear distance of the bars.", "mm", "s_min"),
            Output("tie_spacing", "Largest distance of the stirrups along the anchorage.", "mm", "s_v"),
            Output("tie_diameter", "Smallest diameter of these stirrups.", "mm", "d_v"),
        ),
        formulas=(
            "l_ab = 0.14·f_y/f_t·d, f_t at most that of C60",
            "l_abE = 1.15·l_ab for grades one and two, 1.05·l_ab for grade three, l_ab for grade four",
            "l_ah = 0.4·l_abE in general, 0.5·l_abE for column bars in the top joint, 0.45·l_ab for deep beams",
            "Force without change of sign, c ≥ 2·d and concrete 5 MPa stronger: l_ah = 0.3·l_ab",
            "End support of a beam: l_ah = 6·d for HRB400, 7·d for HRB500",
            "A_b = 4.5·π·d²/4 for a partial head, 9·π·d²/4 for a full head; t_h = d",
            "D_h = √[4·(A_b + π·d²/4)/π]",
            "s_v = min(5·d, 100 mm), d_v = 0.25·d",
        ),
        assumptions=("The bearing area is the area of the head less the area of the bar.",),
        limitations=(
            "Follows JGJ 256-2011. No newer edition was found in December 2026; check before use.",
            "In a joint the head should also reach the far bars of the column or the beam (4.1.3). The length here is only the smallest one.",
            "The head itself needs 15 mm of cover at least, more in wet or salty places (4.1.1).",
            "The rule for beam supports is for a shear force above 0.7·f_t·b·h_0. Below it the bars need the length of GB/T 50010.",
            "For a full head no length in the concrete is asked for. The cone of concrete in front of the head needs its own check.",
        ),
        sources=(
            jgj256("3.1.2", "Size of the head."),
            jgj256("4.1.1 to 4.1.3", "Partial heads."),
            jgj256("4.2.1", "Full heads."),
            gb50010("8.3.1 and 11.1.7", "Basic anchorage length."),
        ),
        related=(
            "mechanical/R-6403",
            "mechanical/R-6002",
            "mechanical/R-6005",
        ),
        formula=_formula,
    )
)
