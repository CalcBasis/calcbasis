"""mechanical/J-4302 — masonry wall or column in fire, residual section (EN 1996-1-2 Annex C)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, en1996_fire, scope_error, wrong

CALC_ID = "mechanical/J-4302"


_TEMPERATURES = {  # table after Figure C.2: theta_1 and theta_2 in degrees Celsius
    "clay": (100.0, 600.0),
    "calcium_silicate": (100.0, 500.0),
    "lightweight": (100.0, 400.0),
    "dense": (100.0, 500.0),
    "aerated": (200.0, 700.0),
}


def _formula(v, ctx):
    thick, width, dead, warm = v["thickness"], v["width"], v["depth_dead"], v["depth_warm"]
    sides = 1.0 if v["exposure"] == "one_side" else 2.0
    if warm < dead:
        raise wrong(CALC_ID, "the hotter line must lie closer to the fire.", "Check depth_dead and depth_warm.")
    if sides == 2.0 and width < thick:
        raise wrong(CALC_ID, "thickness must be the smaller side of the column.", "Swap thickness and width.")
    left = thick - sides * dead
    if left <= 0.0:
        raise scope_error(CALC_ID, "no masonry is left below the upper temperature.", "Use a thicker wall or plaster.")
    beside = 0.0 if sides == 1.0 else 2.0
    whole = left * (width - beside * dead)
    cold = max(thick - sides * warm, 0.0) * max(width - beside * warm, 0.0)
    low, high = _TEMPERATURES[v["material"]]
    height = 1000.0 * v["effective_height"]
    bow = 0.0 if sides == 2.0 else min(height**2 * v["expansion"] * (high - 20.0) / (8.0 * left), height / 20.0)
    shift = max(v["load_eccentricity"] + height / 450.0 + bow, 0.05 * left)
    if shift >= 0.5 * left:
        raise scope_error(
            CALC_ID,
            "the load acts outside the section that is left.",
            "Use a thicker or lower wall, or keep it cooler.",
        )
    bend = max(height / (left * math.sqrt(v["modulus_ratio"])) - 0.063, 0.0) / (0.73 - 1.17 * shift / left)
    factor = (1.0 - 2.0 * shift / left) * math.exp(-(bend**2) / 2.0)
    capacity = factor * v["strength"] * (cold + v["warm_factor"] * (whole - cold)) / 1000.0
    if v["load"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The load in fire is above what the section that is left carries.")
    return {
        "utilization": v["load"] / capacity,
        "capacity": capacity,
        "reduction": factor,
        "cold_area": cold,
        "warm_area": whole - cold,
        "residual_thickness": left,
        "bowing": bow,
        "total_eccentricity": shift,
        "warm_temperature": low,
        "dead_temperature": high,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry wall or column in fire, residual section (EN 1996-1-2 Annex C)",
        version="1.0.0",
        summary="Vertical load that a masonry wall or column carries in a fire, from the cold and the warm part of its section and the bowing towards the heat.",
        keywords=(
            "fire resistance",
            "residual section",
            "isotherm",
            "brick wall in fire",
            "thermal bowing",
            "耐火",
            "抗火",
            "剩余截面",
            "等温线",
            "热弯曲",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "exposure",
                "one_side: a wall that separates rooms, fire on one side. all_round: a column with fire on all four sides.",
                kind="choice",
                choices=("one_side", "all_round"),
            ),
            Param(
                "load",
                "Design vertical load in the fire situation: on the width of the wall, or on the column.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the wall, or smaller side of the column, without plaster.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the wall that is looked at, or larger side of the column.",
                unit="mm",
                symbol="b",
                required=False,
                default=1000.0,
                default_reason="1 m of wall",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_dead",
                "Depth from the hot face at which the masonry reaches the temperature θ_2 and has lost its strength.",
                unit="mm",
                symbol="a_2",
                hard_min=0.0,
            ),
            Param(
                "depth_warm",
                "Depth at which it reaches θ_1, beyond which the wall keeps its cold strength.",
                unit="mm",
                symbol="a_1",
                hard_min=0.0,
            ),
            Param(
                "strength",
                "Design strength of the cold masonry in fire: the characteristic strength over the partial factor for fire, often 1.",
                unit="MPa",
                symbol="f_d1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "warm_factor",
                "Share c of the strength that the warm part keeps, from the National Annex or tests.",
                symbol="c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "material",
                "clay, calcium_silicate, lightweight: pumice concrete, dense: dense aggregate concrete, aerated: aerated concrete.",
                kind="choice",
                choices=("clay", "calcium_silicate", "lightweight", "dense", "aerated"),
            ),
            Param(
                "effective_height", "Effective height.", unit="m", symbol="h_ef", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "expansion",
                "Coefficient of thermal expansion of the masonry (EN 1996-1-1, 3.7.4).",
                unit="1/K",
                symbol="α_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_eccentricity",
                "Eccentricity of the load at mid height from moments and wind, from the centre of the section that is left.",
                unit="mm",
                symbol="e_l",
                required=False,
                default=0.0,
                default_reason="load at the centre",
                hard_min=0.0,
            ),
            Param(
                "modulus_ratio",
                "Elastic modulus over characteristic strength.",
                symbol="K_E",
                required=False,
                default=1000.0,
                default_reason="recommended value of EN 1996-1-1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Load that the section carries in fire.", "kN", "N_Rd"),
            Output("reduction", "Capacity reduction factor at mid height.", "1", "Φ"),
            Output("cold_area", "Area up to θ_1.", "mm**2", "A_1"),
            Output("warm_area", "Area between θ_1 and θ_2.", "mm**2", "A_2"),
            Output("residual_thickness", "Thickness that is still below θ_2.", "mm", "t_Fr"),
            Output("bowing", "Eccentricity from bowing towards the fire.", "mm", "e_θ"),
            Output("total_eccentricity", "Total eccentricity at mid height.", "mm", "e_mk"),
            Output("warm_temperature", "Temperature θ_1 up to which the cold strength holds.", "degC", "θ_1"),
            Output("dead_temperature", "Temperature θ_2 above which no strength is left.", "degC", "θ_2"),
        ),
        formulas=(
            "N_Rd = Φ·f_d1·(A_1 + c·A_2)",
            "one side: e_θ = h_ef²·α_t·(θ_2 − 20)/(8·t_Fr) ≤ h_ef/20",
            "e_mk = e_l + h_ef/450 + e_θ ≥ 0.05·t_Fr",
            "Φ = (1 − 2·e_mk/t_Fr)·exp(−u²/2)",
            "u = (h_ef/(t_Fr·√K_E) − 0.063)/(0.73 − 1.17·e_mk/t_Fr)",
        ),
        assumptions=(
            "The lines of equal temperature run straight along the faces, as in Figure C.1.",
            "The section that is left has one strength for the reduction factor, and its thickness stands for the wall in the slenderness.",
            "Creep in the short time of a fire is left out.",
        ),
        limitations=(
            EC_SCOPE,
            "The depths come from the curves of Figure C.3 for the material and the time, or from tests. They are not worked out here.",
            "The annex is informative, and some countries do not allow it. Then use the tables of Annex B.",
            "A separating wall also needs the check of tightness and of the temperature on the cold side.",
        ),
        sources=(
            en1996_fire("Annex C", "Equations C.1 to C.3b and the temperatures of the table after Figure C.2."),
            en1996("6.1.2.2, Annex G", "Reduction factor at mid height."),
        ),
        related=(
            "mechanical/J-2401",
            "mechanical/J-1106",
            "mechanical/J-1101",
        ),
        formula=_formula,
    )
)
