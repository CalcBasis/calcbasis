"""mechanical/C-4510 — Encased steel column base: concrete and bars (GB 50017)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, cube, gb50010, limit_depth, stress_block
from ._gb import gb50017, not_negative, positive

CALC_ID = "mechanical/C-4510"
SCOPE = "Follows GB 50017-2017, 12.7.7, for the shape and GB/T 50010 for the concrete."


def _formula(v, ctx):
    deep, wide, cover = v["steel_depth"], v["steel_width"], v["cover"]
    height, box = v["encasement_height"], v["section"] != "h_section"
    more_width, more_height = {"none": (1.2, 1.2), "one": (1.1, 1.0), "more": (1.0, 1.0)}[v["basement"]]
    least_cover = max(180.0 if box else 160.0, 0.3 * deep)
    least_height = (2.5 * max(deep, wide) if box else 2.0 * deep) * more_height
    depth, width = deep + 2.0 * cover, wide + 2.0 * cover
    least_depth, least_width = (deep + 2.0 * least_cover) * more_width, (wide + 2.0 * least_cover) * more_width
    if cube(v["concrete"]) < 30.0:
        ctx.warn("weak_concrete", "The concrete must be C30 or stronger.")
    if depth < least_depth * (1.0 - 1e-9) or width < least_width * (1.0 - 1e-9):
        ctx.warn("cover_too_thin", f"The concrete must measure at least {least_depth:.4g} by {least_width:.4g} mm.")
    if height < least_height * (1.0 - 1e-9):
        ctx.warn("too_low", f"The concrete must reach at least {least_height:.4g} mm up the column.")
    arm = height - v["top_tie_distance"]
    if arm <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the top ties lie below the base plate.",
            hint="top_tie_distance counts from the top of the concrete.",
        )
    h0 = depth - v["edge_distance"]
    if h0 <= deep + cover:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not fit between the steel and the edge.",
            hint="Make cover larger or edge_distance smaller.",
        )
    fc, ft = CONCRETE[v["concrete"]][:2]
    fy = STEEL[v["bar_steel"]][1]
    alpha = stress_block(v["concrete"])[0]
    pull = v["moment"] * 1e6 / (alpha * fc * width * h0**2)
    limit = limit_depth(v["concrete"], v["bar_steel"])
    if pull >= limit * (1.0 - 0.5 * limit):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the concrete is too small for this moment.", hint="Make cover larger."
        )
    ratio = 1.0 - math.sqrt(1.0 - 2.0 * pull)
    zone = ratio * h0
    if zone > cover:
        ctx.warn(
            "zone_reaches_steel",
            "The pressed zone of the concrete reaches the steel column. The concrete in front of it is thinner than the formula takes.",
        )
    bars = alpha * fc * width * zone / fy
    least = max(0.002, 0.45 * ft / fy) * width * depth
    shear = max(v["moment"] * 1000.0 / arm, v["shear"])
    net = width - wide
    top = 0.25 * min(1.0, 1.0 - 0.2 * (cube(v["concrete"]) - 50.0) / 30.0) * fc * net * h0 / 1000.0
    if shear > top * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shear of {shear:.4g} kN is more than the concrete beside the steel can carry ({top:.4g} kN).",
            hint="Make the concrete higher or thicker.",
        )
    tie = min(STEEL[v["tie_steel"]][1], 360.0)
    plain = 0.7 * ft * net * h0 / 1000.0
    needed = max((shear - plain) * 1000.0 / (tie * h0), 0.24 * ft / tie * net)
    result = {
        "bar_area": max(bars, least),
        "bar_area_moment": bars,
        "bar_area_least": least,
        "encasement_shear": shear,
        "tie_area": needed * 100.0,
        "concrete_shear": plain,
        "shear_limit": top,
        "encasement_depth": depth,
        "encasement_width": width,
        "least_depth": least_depth,
        "least_width": least_width,
        "least_height": least_height,
        "force_arm": arm,
    }
    if v["bar_diameter"] is not None:
        result["bar_count"] = float(math.ceil(max(bars, least) / (math.pi / 4.0 * v["bar_diameter"] ** 2) - 1e-9))
        result["least_embedment"] = 25.0 * v["bar_diameter"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Encased steel column base: concrete and bars (GB 50017)",
        version="1.0.0",
        summary="Size, bars and ties of the concrete around the foot of a steel column, which carries the moment to the foundation as a short cantilever, to GB 50017-2017, 12.7.7, with GB/T 50010.",
        keywords=(
            "concrete around a steel column foot",
            "column foot in concrete",
            "encased column base",
            "steel column base",
            "column base",
            "concrete encasement",
            "longitudinal bars",
            "ties",
            "shear",
            "moment transfer",
            "外包式柱脚",
            "钢柱脚",
            "外包混凝土",
            "柱脚弯矩",
            "主筋",
            "箍筋",
            "GB 50017",
        ),
        inputs=(
            Param("section", "Section of the steel column.", kind="choice", choices=("h_section", "box", "pipe")),
            positive(
                "steel_depth",
                "Depth of the steel section in the plane of the moment. For a pipe the diameter.",
                "mm",
                "h_s",
            ),
            positive("steel_width", "Width of the steel section. For a pipe the diameter.", "mm", "b_s"),
            positive("cover", "Thickness of the concrete around the steel.", "mm", "c_e"),
            positive("encasement_height", "Height of the concrete above the base plate.", "mm", "H_e"),
            Param(
                "basement",
                "Basement levels below the column: without one the concrete must be larger.",
                kind="choice",
                choices=("none", "one", "more"),
                default="none",
                default_reason="the largest size",
            ),
            not_negative("moment", "Design moment at the base plate.", "kN*m", "M"),
            not_negative("shear", "Design shear in the column at the base.", "kN", "V"),
            Param(
                "concrete",
                "Concrete of the encasement.",
                kind="choice",
                choices=("C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60"),
            ),
            Param("bar_steel", "Steel of the upright bars.", kind="choice", choices=("HRB400", "HRB500")),
            Param(
                "tie_steel",
                "Steel of the ties.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HPB300",
                default_reason="the weakest grade",
            ),
            positive(
                "edge_distance", "Distance from the centre of the pulled bars to the edge of the concrete.", "mm", "a_s"
            ),
            positive(
                "top_tie_distance",
                "Distance of the top ties below the top of the concrete.",
                "mm",
                "a_t",
                default=100.0,
                default_reason="three ties close to the top",
            ),
            positive("bar_diameter", "Diameter of the upright bars, for their number.", "mm", "d", False),
        ),
        outputs=(
            Output("bar_area", "Area of the upright bars on each side that is pulled.", "mm**2", "A_s"),
            Output("bar_count", "Number of these bars.", "1", "n"),
            Output("tie_area", "Area of all legs of the ties for each 100 mm of height.", "mm**2", "A_sv"),
            Output("encasement_shear", "Shear in the concrete.", "kN", "V_e"),
            Output("concrete_shear", "Shear that the concrete carries without ties.", "kN", "V_c"),
            Output("shear_limit", "Largest shear for this size.", "kN", "V_max"),
            Output("bar_area_moment", "Bars for the moment alone.", "mm**2", "A_s1"),
            Output("bar_area_least", "Least bars on one side.", "mm**2", "A_s2"),
            Output("encasement_depth", "Depth of the concrete.", "mm", "D_e"),
            Output("encasement_width", "Width of the concrete.", "mm", "B_e"),
            Output("least_depth", "Least depth of the concrete.", "mm", "D_min"),
            Output("least_width", "Least width of the concrete.", "mm", "B_min"),
            Output("least_height", "Least height of the concrete.", "mm", "H_min"),
            Output("force_arm", "Height of the top ties above the base plate.", "mm", "L_r"),
            Output("least_embedment", "Least length of the bars in the foundation.", "mm", "l_a"),
        ),
        formulas=(
            "D_e = h_s + 2·c_e, B_e = b_s + 2·c_e, L_r = H_e − a_t",
            "H_min = 2·h_s (H) or 2.5·max(h_s, b_s), times 1.2 without a basement",
            "M = α_1·f_c·B_e·x·(h_0 − x/2), A_s1 = α_1·f_c·B_e·x/f_y, h_0 = D_e − a_s",
            "A_s2 = max(0.002, 0.45·f_t/f_y)·B_e·D_e, A_s = max(A_s1, A_s2)",
            "V_e = max(M/L_r, V)",
            "V_max = 0.25·β_c·f_c·(B_e − b_s)·h_0, V_c = 0.7·f_t·(B_e − b_s)·h_0",
            "A_sv/100 mm = max((V_e − V_c)/(f_yv·h_0), 0.24·f_t·(B_e − b_s)/f_yv)",
        ),
        assumptions=(
            "The steel column gives its moment to the concrete at the top ties, and the base plate carries no moment. The concrete then acts as a cantilever (commentary of 12.7.7).",
            "For the shear only the concrete beside the steel counts, which is on the safe side.",
            "The compression in the column goes straight through the base plate and does not help the bars.",
        ),
        limitations=(
            SCOPE,
            "Put at least three ties of 12 mm at the top, stiffeners in the column at that height, and further ties every 100 mm.",
            "The upright bars go 25 diameters into the foundation. The four corner bars get hooks of 150 mm.",
            "The base plate is at least 16 mm thick. The anchor bolts are M16 or larger and 20 diameters long.",
            "Fill pipes and boxes with concrete to above the encasement.",
            "The foundation below needs its own check. For columns that are set into the foundation see G-6309 and G-6310.",
        ),
        sources=(
            gb50017("12.7.7", "Size and model of encased column bases."),
            gb50010("6.2.10, 6.3.1, 6.3.4, 8.5.1 and 9.2.9", "Bending, shear and least steel."),
        ),
        related=(
            "mechanical/G-6309",
            "mechanical/G-6310",
            "mechanical/C-4501",
            "mechanical/C-4502",
        ),
        formula=_formula,
    )
)
