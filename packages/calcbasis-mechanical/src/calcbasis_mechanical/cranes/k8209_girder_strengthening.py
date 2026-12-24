"""mechanical/K-8209 — stresses of a girder with plates welded on later."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8209"


def _formula(v, ctx):
    area, inertia, height, low = v["area"] * 100.0, v["inertia"] * 1e4, v["height"], v["center_height"]
    if low >= height:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the center lies above the girder.", hint="Check center_height and height."
        )
    plates = []  # area, center above the bottom edge of the old girder, own second moment
    sizes = {}
    for side in ("top", "bottom"):
        wide, thick = v[f"{side}_width"], v[f"{side}_thickness"]
        if (wide is None) != (thick is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the {side} plate needs width and thickness.",
                hint="Enter both values, or neither.",
            )
        if wide is None:
            continue
        sizes[side] = thick
        middle = height + thick / 2.0 if side == "top" else -thick / 2.0
        plates.append((wide * thick, middle, wide * thick**3 / 12.0, side))
    if not plates:
        raise CalcError("missing_input", f"{CALC_ID}: there is no new plate.", hint="Enter a top or a bottom plate.")
    whole = area + sum(p[0] for p in plates)
    center = (area * low + sum(p[0] * p[1] for p in plates)) / whole
    new = inertia + area * (low - center) ** 2 + sum(p[2] + p[0] * (p[1] - center) ** 2 for p in plates)
    before, later = v["moment_before"] * 1e6, v["moment_after"] * 1e6

    def old(y):  # bending stress of the old girder, tension positive, at height y
        return before * (low - y) / inertia + later * (center - y) / new

    result = {
        "new_area": whole / 100.0,
        "new_center": center,
        "new_inertia": new / 1e4,
        "old_top": old(height),
        "old_bottom": old(0.0),
        "unstrengthened_top": (before + later) * (low - height) / inertia,
        "unstrengthened_bottom": (before + later) * low / inertia,
    }
    if "top" in sizes:
        result["top_plate"] = later * (center - height - sizes["top"]) / new
    if "bottom" in sizes:
        result["bottom_plate"] = later * (center + sizes["bottom"]) / new
    result["relief_top"] = 100.0 * (1.0 - result["old_top"] / result["unstrengthened_top"])
    result["relief_bottom"] = 100.0 * (1.0 - result["old_bottom"] / result["unstrengthened_bottom"])
    if v["shear_after"] > 0.0:
        for part, y, _, side in plates:
            result[f"{side}_weld_flow"] = v["shear_after"] * 1000.0 * part * abs(y - center) / new
    worst = max(abs(x) for k, x in result.items() if k in ("old_top", "old_bottom", "top_plate", "bottom_plate"))
    result["largest_stress"] = worst
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * worst / v["allowable_stress"]
        if worst > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("stress_too_high", "The largest stress is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Girder strengthened with welded plates",
        version="1.0.0",
        summary="Stresses in the old girder and in new cover plates when a crane girder is strengthened with or without its load on, with the new section values and the shear flow for the welds.",
        keywords=(
            "strengthening crane girder cover plate",
            "reinforce girder under load stress",
            "welded cover plate existing beam",
            "girder upgrade capacity",
            "主梁 贴板 加固 应力",
            "带载 加固 卸载 加固 梁",
            "起重机 主梁 加固 盖板",
        ),
        inputs=(
            positive("area", "Area of the old girder.", "cm**2", "A"),
            positive("inertia", "Its second moment of area.", "cm**4", "I"),
            positive("height", "Its height.", "mm", "h"),
            positive("center_height", "Its center above the bottom edge.", "mm", "e_u"),
            positive("top_width", "Width of a new plate on the top.", "mm", "b_o", required=False),
            positive("top_thickness", "Its thickness.", "mm", "t_o", required=False),
            positive("bottom_width", "Width of a new plate below the bottom.", "mm", "b_u", required=False),
            positive("bottom_thickness", "Its thickness.", "mm", "t_u", required=False),
            optional_zero(
                "moment_before",
                "Moment that acts while the plates are welded on, such as own weight.",
                "kN*m",
                "M_0",
                "girder fully supported",
            ),
            positive("moment_after", "Moment that is added later, such as the trolley with load.", "kN*m", "M_1"),
            optional_zero(
                "shear_after", "Shear force that is added later, for the welds.", "kN", "V_1", "welds not checked"
            ),
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("new_area", "Area with the plates.", "cm**2", "A_1"),
            Output("new_center", "New center above the old bottom edge.", "mm", "e_1"),
            Output("new_inertia", "New second moment of area.", "cm**4", "I_1"),
            Output("old_top", "Stress at the top edge of the old girder. Negative: compression.", "MPa", "σ_o"),
            Output("old_bottom", "Stress at its bottom edge.", "MPa", "σ_u"),
            Output("top_plate", "Stress at the outside of the top plate.", "MPa", "σ_po"),
            Output("bottom_plate", "Stress at the outside of the bottom plate.", "MPa", "σ_pu"),
            Output("unstrengthened_top", "Stress at the top edge without the plates.", "MPa", "σ_o0"),
            Output("unstrengthened_bottom", "Stress at the bottom edge without the plates.", "MPa", "σ_u0"),
            Output("relief_top", "Relief of the top edge.", "percent", "r_o"),
            Output("relief_bottom", "Relief of the bottom edge.", "percent", "r_u"),
            Output("top_weld_flow", "Shear flow in the welds of the top plate, all welds together.", "N/mm", "q_o"),
            Output("bottom_weld_flow", "Shear flow in the welds of the bottom plate.", "N/mm", "q_u"),
            Output("largest_stress", "Largest stress.", "MPa", "σ_max"),
            Output("utilization", "Largest stress over the allowable stress.", "percent", "U"),
        ),
        formulas=(
            "A_1 = A + Σ A_p, e_1 = (A·e_u + Σ A_p·y_p)/A_1",
            "I_1 = I + A·(e_u − e_1)² + Σ [I_p + A_p·(y_p − e_1)²]",
            "σ(y) = M_0·(e_u − y)/I + M_1·(e_1 − y)/I_1 in the old girder",
            "σ_p(y) = M_1·(e_1 − y)/I_1 in the new plates",
            "q = V_1·A_p·|y_p − e_1|/I_1",
            "r = 1 − σ/σ_0, σ_0 = (M_0 + M_1)·(e_u − y)/I",
        ),
        assumptions=(
            "The steel stays elastic, and the moment bends the girder down, so the bottom is in tension.",
            "The plates run past the section by enough length to take up their force.",
        ),
        limitations=(
            "Welding on a loaded member heats it and lowers its strength for a short time. Plan the order of the welds.",
            "Plate ends are weak against fatigue. Check them there with the full stress range.",
            "Shrinking of the welds bends the girder and adds stresses that are left out here.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3002", "mechanical/K-3007", "mechanical/K-2501", "mechanical/K-2201"),
        formula=_formula,
    )
)
