"""mechanical/J-4407 — shear resistance of a masonry wall strengthened with fibre sheets (GB 50702)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    OLD_SHEAR,
    SHEAR_DESIGN,
    STRENGTHENING_SCOPE,
    between,
    gb50702,
    missing,
    scope_error,
    with_new_shear,
)

CALC_ID = "mechanical/J-4407"


_STRENGTH = {  # Table 9.1.7: design strength in MPa for important and for general members
    "carbon_sheet_2": (1400.0, 2000.0),
    "carbon_sheet_3": (None, 1200.0),
    "carbon_plate_2": (1000.0, 1400.0),
    "glass_s": (500.0, 700.0),
    "glass_e": (350.0, 500.0),
}
_LEVEL = (0.40, 0.50, 0.55, 0.60, 0.65)  # Table 9.2.3-1, height over length 0.4, 0.6 ... 1.2
_CROSSED = (1.0, 0.85, 0.70, 0.60)  # Table 9.2.3-2, 1 to 4 strips


def _formula(v, ctx):
    strength, count = _STRENGTH[v["fibre"]][v["importance"] == "general"], v["strips"]
    if strength is None:
        raise scope_error(CALC_ID, "carbon cloth of grade III is not for important members.", "Use grade II.")
    strength *= 0.28
    if v["pattern"] == "horizontal":
        ratio, level = v["wall_ratio"], 1.0
        if ratio is None:
            raise missing(
                CALC_ID, "horizontal strips need the height over the length of the wall.", "Enter wall_ratio."
            )
        if not 0.4 - 1e-9 <= ratio <= 1.2 + 1e-9:
            raise scope_error(
                CALC_ID, "Table 9.2.3-1 holds for a height over length of 0.4 to 1.2.", "Use crossed strips."
            )
        place = min(max((ratio - 0.4) / 0.2, 0.0), 4.0)
        first = min(int(place), 3)
        factor = between(_LEVEL[first], _LEVEL[first + 1], place - first)
    else:
        if v["angle"] is None:
            raise missing(CALC_ID, "crossed strips need the angle of the fibres.", "Enter angle.")
        if count > 4:
            raise scope_error(CALC_ID, "Table 9.2.3-2 ends at four strips.", "Use fewer and wider strips.")
        if not 0.0 <= v["angle"] < 90.0:
            raise scope_error(
                CALC_ID, "the angle must lie between 0 and 90 degrees.", "Measure it from the horizontal."
            )
        factor, level = _CROSSED[int(count) - 1], math.cos(math.radians(v["angle"]))
    cap = 1.4 * (0.9 if v["condition"] == "strong" else 1.0)
    added = factor * strength * count * v["strip_area"] * level / 1000.0
    out = with_new_shear(v, ctx, added, 0.85 if v["composite"] == "yes" else 1.0, cap)
    return out | {"fibre_strength": strength, "work_factor": factor, "limit": cap * v["masonry_resistance"]}


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a masonry wall strengthened with fibre sheets (GB 50702)",
        version="1.0.0",
        summary="Shear resistance, with or without an earthquake, of a masonry wall with strips of carbon or glass fibre glued to it.",
        keywords=(
            "fibre reinforced polymer",
            "FRP",
            "CFRP",
            "carbon fibre",
            "glass fibre",
            "纤维复合材",
            "碳纤维布",
            "玻璃纤维",
            "粘贴纤维",
            "shear strengthening",
            "seismic strengthening",
            "抗剪加固",
            "抗震加固",
            "受剪承载力",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design shear force in the plane of the wall.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SHEAR_DESIGN,
            OLD_SHEAR,
            Param(
                "fibre",
                "Kind of the material: carbon_sheet_2 and carbon_sheet_3 are cloth of high-strength grade II and III, carbon_plate_2 is a plate of grade II, glass_s and glass_e are glass fibre.",
                kind="choice",
                choices=("carbon_sheet_2", "carbon_sheet_3", "carbon_plate_2", "glass_s", "glass_e"),
            ),
            Param(
                "importance",
                "important: member whose failure endangers the whole structure. general: other member.",
                kind="choice",
                choices=("important", "general"),
                required=False,
                default="important",
                default_reason="lower strength",
            ),
            Param(
                "pattern",
                "horizontal: level strips. crossed: strips that cross at an angle.",
                kind="choice",
                choices=("horizontal", "crossed"),
            ),
            Param(
                "wall_ratio",
                "Height over length of the wall, 0.4 to 1.2. For horizontal strips only.",
                symbol="r_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strips",
                "Number of strips that the inclined crack crosses. With strips on both faces: horizontal counts all, crossed at most 4.",
                symbol="n",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "strip_area",
                "Area of the fibres of one strip: width times calculated thickness.",
                unit="mm**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the fibres and the horizontal. For crossed strips only.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "condition",
                "normal. strong: the old mortar is at least M5 and the axial load of the wall is at least half of its resistance, which lowers the limit of the gain.",
                kind="choice",
                choices=("normal", "strong"),
                required=False,
                default="normal",
                default_reason="usual case",
            ),
            Param(
                "composite",
                "yes: the old wall is composite masonry with concrete or mortar layers, which has a seismic factor of 0.85 here.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain masonry",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the strengthened wall.", "kN", "V_R"),
            Output(
                "added_resistance", "Part of the fibres, over their seismic factor with an earthquake.", "kN", "V_F"
            ),
            Output("gain", "Resistance after strengthening over that of the old wall.", "1", "r_V"),
            Output(
                "fibre_strength",
                "Strength of the fibres that counts for shear, 0.28 times the design strength.",
                "MPa",
                "f_f",
            ),
            Output("work_factor", "Share of the strips that works, Table 9.2.3-1 or 9.2.3-2.", "1", "α_f"),
            Output("limit", "Largest resistance that the code allows after strengthening.", "kN", "V_max"),
        ),
        formulas=(
            "V_F = α_f·f_f·n·A_f·cos α",
            "f_f = 0.28·design strength of Table 9.1.7",
            "V_R = V_m + V_F ≤ 1.4·α_v·V_m, with an earthquake V_m + V_F/γ_RE",
            "α_v = 1.0, or 0.9 for strong mortar under high load; γ_RE = 1.0, composite 0.85",
            "U = V/V_R",
        ),
        assumptions=(
            "The ends of all strips are anchored with cross strips as 9.4.3 asks. Strips without anchorage do not count.",
            "Between the values of Table 9.2.3-1 straight lines are used.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "For horizontal and crossed strips on one wall, work out both parts on their own and add them.",
            "The old wall alone must still carry the loads without the earthquake, since glue fails in a fire.",
            "For an earthquake the code asks for continuous strips.",
        ),
        sources=(gb50702("9.1.7, 9.2.2, 9.2.3, 9.3.2", "Equations 9.2.2-1 to 9.3.2-2, Tables 9.1.7-1 to 9.2.3-2."),),
        related=(
            "mechanical/J-2203",
            "mechanical/J-4005",
            "mechanical/J-4402",
            "mechanical/J-4404",
            "mechanical/J-4408",
        ),
        formula=_formula,
    )
)
