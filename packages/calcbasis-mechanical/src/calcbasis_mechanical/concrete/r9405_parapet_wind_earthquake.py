"""mechanical/R-9405 — Concrete parapet: wind and earthquake (GB/T 50011)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_live_sources import gb55001
from ..loads._gb_seismic_sources import gb50011, gb55002
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    least_ratio,
    limit_depth,
    one_side_steel,
    stress_block,
)

CALC_ID = "mechanical/R-9405"


def _formula(v, ctx):
    height, thick, cover = v["height"], v["thickness"], v["bar_edge"]
    depth = thick - cover
    if depth <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: bar_edge must be below the thickness.", hint="Both are in mm.")
    own = v["unit_weight"] * thick / 1000.0 * height
    ledge = v["cornice_weight"]
    if v["cornice_offset"] > 0.0 and ledge <= 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: cornice_offset needs cornice_weight.", hint="Give both, or leave both out."
        )
    rate = v["function_factor"] * v["class_factor"] * v["state_factor"] * v["place_factor"] * v["alpha_max"]
    quake = rate * (own + ledge)
    shake = rate * (own * height / 2.0 + ledge * height)
    hang = ledge * v["cornice_offset"] / 1000.0
    blow = v["wind_pressure"] * height**2 / 2.0
    rail = v["rail_push"] * height
    dead, live, wind, shock = v["dead_factor"], v["live_factor"], v["wind_factor"], v["quake_factor"]
    cases = {
        "wind_moment": (dead * hang + wind * blow, wind * v["wind_pressure"] * height),
        "rail_moment": (
            dead * hang + live * rail + 0.6 * wind * blow,
            live * v["rail_push"] + 0.6 * wind * v["wind_pressure"] * height,
        ),
        "quake_moment": (
            dead * hang + shock * shake + 0.2 * wind * blow,
            shock * quake + 0.2 * wind * v["wind_pressure"] * height,
        ),
    }
    result = {"quake_factor_total": rate, "quake_force": quake, **{name: value[0] for name, value in cases.items()}}
    moment, shear = max(value[0] for value in cases.values()), max(value[1] for value in cases.values())
    fc, ft = CONCRETE[v["concrete"]][:2]
    strength = STEEL[v["steel"]][1]
    found = one_side_steel(moment * 1e6, 1000.0, depth, stress_block(v["concrete"])[0] * fc, strength)
    if found is None or found[1] > limit_depth(v["concrete"], v["steel"]) * depth:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the parapet is too thin for this moment.", hint="Use a thicker parapet."
        )
    least = least_ratio(v["concrete"], v["steel"]) * 1000.0 * thick
    result |= {
        "design_moment": moment,
        "design_shear": shear,
        "needed_steel": found[0],
        "least_steel": least,
        "face_steel": max(found[0], least),
        "shear_utilization": 100.0 * shear * 1000.0 / (0.7 * ft * 1000.0 * depth),
    }
    if v["steel_area"] is not None:
        result["utilization"] = 100.0 * result["face_steel"] / v["steel_area"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_few_bars", "The bars on each face are not enough.")
    if result["shear_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear", "The shear force is above the strength without stirrups. Use a thicker parapet.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete parapet: wind and earthquake (GB/T 50011)",
        version="1.0.0",
        summary="Moments and shear at the foot of a concrete parapet on a roof from wind, earthquake and a push on the rail, with the bars on each face. It can carry a cornice at its top.",
        keywords=(
            "parapet",
            "cornice",
            "roof edge",
            "cantilever wall",
            "non-structural",
            "earthquake",
            "wind",
            "GB/T 50011 13.2.3",
            "女儿墙",
            "檐口",
            "挑檐",
            "悬臂",
            "非结构构件",
            "抗震",
            "风荷载",
        ),
        inputs=(
            positive("height", "Height of the parapet above the roof slab.", "m", "h"),
            positive("thickness", "Thickness of the parapet.", "mm", "t"),
            positive("bar_edge", "Distance from the middle of the upright bars to the face.", "mm", "a_s"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "unit_weight",
                "Unit weight of the wall with its finish.",
                unit="kN/m**3",
                symbol="γ_c",
                default=25.0,
                default_reason="concrete without finish",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            not_negative(
                "wind_pressure", "Wind pressure on the parapet, characteristic, both faces together.", "kPa", "w_k"
            ),
            Param(
                "rail_push",
                "Level push at the top for each metre, characteristic.",
                unit="kN/m",
                symbol="q_r",
                default=0.0,
                default_reason="no people at the parapet",
                hard_min=0.0,
            ),
            Param(
                "cornice_weight",
                "Weight of a cornice at the top for each metre.",
                unit="kN/m",
                symbol="G_c",
                default=0.0,
                default_reason="no cornice",
                hard_min=0.0,
            ),
            Param(
                "cornice_offset",
                "Distance from the middle of the wall to the centre of the cornice.",
                unit="mm",
                symbol="e_c",
                default=0.0,
                default_reason="no cornice",
                hard_min=0.0,
            ),
            Param(
                "alpha_max",
                "Largest seismic coefficient for the frequent earthquake, such as 0.08 for degree 7.",
                unit="1",
                symbol="α_max",
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "function_factor",
                "Function factor γ (Table M.2.2): 1.4 for the outer wall of a building of class B, 1.0 for class C.",
                unit="1",
                symbol="γ",
                default=1.0,
                default_reason="building of class C",
                hard_min=1.0,
                hard_max=1.4,
            ),
            Param(
                "class_factor",
                "Class factor η (Table M.2.2): 0.9 for an outer wall.",
                unit="1",
                symbol="η_c",
                default=0.9,
                default_reason="outer wall, Table M.2.2",
                hard_min=0.6,
                hard_max=1.2,
            ),
            Param(
                "state_factor",
                "State factor ζ1: 2.0 for a part that stands free.",
                unit="1",
                symbol="ζ_1",
                default=2.0,
                default_reason="13.2.3, a cantilever",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "place_factor",
                "Place factor ζ2: 2.0 at the top of the building, 1.0 at its foot.",
                unit="1",
                symbol="ζ_2",
                default=2.0,
                default_reason="13.2.3, top of the building",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "dead_factor",
                "Load factor of the weight.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Load factor of the push on the rail.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "wind_factor",
                "Load factor of the wind.",
                unit="1",
                symbol="γ_w",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "quake_factor",
                "Load factor of the earthquake.",
                unit="1",
                symbol="γ_Eh",
                default=1.4,
                default_reason="GB 55002, 4.3.2",
                hard_min=1.0,
                hard_max=1.5,
            ),
            positive("steel_area", "Upright bars on each face.", "mm**2/m", "A_s", False),
        ),
        outputs=(
            Output("quake_factor_total", "Level force over weight in the earthquake.", "1", "k_E"),
            Output("quake_force", "Level force of the earthquake for each metre.", "kN/m", "F_E"),
            Output("wind_moment", "Design moment at the foot with wind.", "kN*m/m", "M_1"),
            Output("rail_moment", "Design moment with a push on the rail and part of the wind.", "kN*m/m", "M_2"),
            Output("quake_moment", "Design moment with the earthquake and part of the wind.", "kN*m/m", "M_3"),
            Output("design_moment", "Largest of the three.", "kN*m/m", "M"),
            Output("design_shear", "Largest shear force at the foot.", "kN/m", "V"),
            Output("needed_steel", "Bars that this moment needs.", "mm**2/m", "A_sm"),
            Output("least_steel", "Least bars of a slab.", "mm**2/m", "A_smin"),
            Output("face_steel", "Upright bars on each face.", "mm**2/m", "A_sf"),
            Output("shear_utilization", "Shear force over 0.7·f_t·b·h_0.", "percent", "η_v"),
            Output("utilization", "Needed bars over the bars you have.", "percent", "η"),
        ),
        formulas=(
            "k_E = γ·η_c·ζ_1·ζ_2·α_max",
            "F_E = k_E·(G_w + G_c), G_w = γ_c·t·h",
            "M_1 = γ_G·G_c·e_c + γ_w·w_k·h²/2",
            "M_2 = γ_G·G_c·e_c + γ_Q·q_r·h + 0.6·γ_w·w_k·h²/2",
            "M_3 = γ_G·G_c·e_c + γ_Eh·k_E·(G_w·h/2 + G_c·h) + 0.2·γ_w·w_k·h²/2",
            "M = max(M_1, M_2, M_3) = f_y·A_sm·(h_0 − x/2), x = f_y·A_sm/(α_1·f_c·b)",
            "A_smin = max(0.2 %, 0.45·f_t/f_y)·b·t",
            "η_v = V/(0.7·f_t·b·h_0)",
        ),
        assumptions=(
            "The parapet is a cantilever from the roof slab, taken for a strip of one metre.",
            "Wind and earthquake can come from both sides, so both faces get the same bars.",
            "The factor γ_RE is taken as 1, which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The roof slab or edge beam must take over the moment at the foot. Lead the bars into it with their full anchorage.",
            "A long parapet needs joints against cracks from sun and shrinkage. The bars along the wall are not covered.",
            "The cornice itself is a small cantilever. For it use the page for cantilever slabs (mechanical/R-3508).",
            "The wind pressure at the edge of a roof is high. Take it from the wind code for cladding.",
            "Masonry parapets have other rules.",
        ),
        sources=(
            gb50011("13.2.3 and Table M.2.2", "Earthquake force on parts of a building."),
            gb55002("4.3.2", "Load factors with an earthquake."),
            gb55001("3.1.13", "Load factors."),
            gb50010("6.2.10, 6.3.3 and 8.5.1", "Bending, shear and least bars."),
        ),
        related=(
            "mechanical/R-3508",
            "mechanical/L-8201",
            "mechanical/R-3002",
        ),
        formula=_formula,
    )
)
