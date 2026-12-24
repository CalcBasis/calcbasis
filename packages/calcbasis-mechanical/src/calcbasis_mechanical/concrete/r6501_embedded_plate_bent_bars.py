"""mechanical/R-6501 — Embedded plate with bent anchor bars, also for earthquakes (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-6501"


def _formula(v, ctx):
    fc, ft = CONCRETE[v["concrete"]][:2]
    real = STEEL[v["steel"]][1]
    fy = min(real, 300.0)
    d, bent = v["straight_diameter"], v["bent_diameter"]
    count = v["straight_count"]
    quake = v["earthquake"] == "yes"
    grow, longer = (1.25, 1.1) if quake else (1.0, 1.0)
    factor = min((4.0 - 0.08 * d) * math.sqrt(fc / fy), 0.7)
    straight = count * math.pi * d**2 / 4.0
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the straight bars are too thick for the formula of 9.7.2.",
            hint="Use bars of 8 to 25 mm.",
        )
    counted = straight if v["straight_role"] == "loaded" else 0.0
    shear = v["shear"] * 1e3
    needed = max(grow * 1.4 * shear / fy - 1.25 * factor * counted, 0.0)
    shape = 0.16 if v["steel"] == "HPB300" else 0.14
    anchor = max(shape * real / min(ft, CONCRETE["C60"][1]) * bent, 200.0) * longer
    result = {
        "needed_area": needed,
        "shear_factor": factor,
        "straight_area": straight,
        "straight_share": 100.0 * min(1.25 * factor * counted / (grow * 1.4 * shear / fy), 1.0),
        "bent_anchorage": anchor,
        "straight_anchorage": 15.0 * d * longer,
        "steel_strength": fy,
    }
    if v["bent_count"] is not None:
        given = v["bent_count"] * math.pi * bent**2 / 4.0
        strength = fy * (given + 1.25 * factor * counted) / (1.4 * grow)
        result |= {"bent_area": given, "strength": strength / 1e3, "utilization": 100.0 * shear / strength}
        if shear > strength * (1.0 + 1e-9):
            ctx.warn("too_few_bars", "The anchor bars are too weak for the shear force. Add bent bars.")
    if not 15.0 * (1.0 - 1e-9) <= v["bend_angle"] <= 45.0 * (1.0 + 1e-9):
        ctx.warn("bend_angle", "The angle between the bent bars and the plate should be 15 to 45 degrees.")
    if not 8.0 <= d <= 25.0:
        ctx.warn("bar_size", "The straight bars should be 8 to 25 mm thick.")
    if quake:
        ctx.warn(
            "closed_stirrup",
            "11.1.9 asks for one closed stirrup of at least 10 mm around the anchor bars close to the plate, a thicker plate, and a place outside the plastic hinges.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Embedded plate with bent anchor bars, also for earthquakes (GB/T 50010)",
        version="1.0.0",
        summary="Area and length of the bent anchor bars that carry the shear force of an embedded plate together with straight bars, with the increase for earthquakes.",
        keywords=(
            "embedded plate",
            "bent anchor bars",
            "anchor plate",
            "shear",
            "earthquake",
            "GB/T 50010",
            "预埋件",
            "弯折锚筋",
            "弯起锚筋",
            "抗震预埋件",
            "直锚筋",
        ),
        inputs=(
            positive("shear", "Design shear force along the plate.", "kN", "V"),
            Param("straight_count", "Number of straight anchor bars.", whole=True, unit="1", symbol="n", hard_min=1),
            positive("straight_diameter", "Diameter of the straight bars.", "mm", "d"),
            positive("bent_diameter", "Diameter of the bent bars.", "mm", "d_b"),
            Param(
                "bent_count",
                "Number of bent bars, for a check.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=1,
                required=False,
            ),
            Param(
                "bend_angle",
                "Angle between the bent bars and the plate.",
                unit="deg",
                symbol="θ",
                default=30.0,
                default_reason="in the middle of the allowed range",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "straight_role",
                "loaded: the straight bars are designed for the shear. detail_only: they are only there to hold the plate, so they do not count.",
                kind="choice",
                choices=("loaded", "detail_only"),
                default="loaded",
                default_reason="straight bars placed as for C-4508",
            ),
            Param(
                "earthquake",
                "Does the force come from a load case with an earthquake?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no earthquake",
            ),
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("needed_area", "Area of the bent bars that is needed.", "mm**2", "A_sb"),
            Output("bent_area", "Area of the given bent bars.", "mm**2", "A_b"),
            Output("strength", "Shear force that all bars carry.", "kN", "V_u"),
            Output("utilization", "Shear force over this strength.", "percent", "η"),
            Output("shear_factor", "Shear factor of the straight bars.", "1", "α_v"),
            Output("straight_area", "Area of the straight bars.", "mm**2", "A_s"),
            Output("straight_share", "Part of the shear force that the straight bars carry.", "percent", "β_s"),
            Output("bent_anchorage", "Least anchorage length of the bent bars.", "mm", "l_a"),
            Output("straight_anchorage", "Least length of the straight bars, in shear only.", "mm", "l_s"),
            Output("steel_strength", "Strength of the bars that counts, at most 300 MPa.", "MPa", "f_y"),
        ),
        formulas=(
            "A_sb = k·1.4·V/f_y - 1.25·α_v·A_s, k = 1.25 in an earthquake, else 1",
            "α_v = (4.0 - 0.08·d)·√(f_c/f_y) ≤ 0.7",
            "A_s = n·π·d²/4, 0 if the straight bars are only a detail",
            "V_u = f_y·(A_b + 1.25·α_v·A_s)/(1.4·k), η = V/V_u, β_s = 1.25·α_v·A_s/(k·1.4·V/f_y) ≤ 100 %",
            "l_a = k_l·max(α_b·f_y0/f_t·d_b, 200 mm), l_s = k_l·15·d, k_l = 1.10 in an earthquake, else 1; f_y0 without the limit of 300 MPa",
        ),
        assumptions=("The bars stand symmetrically, and the shear force acts along the plate toward the bent bars.",),
        limitations=(
            SCOPE,
            "Only for shear. A pull or a moment needs straight bars from C-4508.",
            "11.1.9 raises the area of the straight bars by 25 %. The page raises the need for both kinds, as its commentary does.",
            "The anchorage length holds for ribbed bars up to 25 mm without epoxy; plain bars also need hooks.",
            "Keep the edge distances and spacings of 9.7.4.",
        ),
        sources=(
            gb50010("9.7.2 to 9.7.4", "Embedded plates."),
            gb50010("11.1.9", "Embedded plates in an earthquake."),
            gb50010("8.3.1", "Anchorage length."),
        ),
        related=(
            "mechanical/C-4508",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
