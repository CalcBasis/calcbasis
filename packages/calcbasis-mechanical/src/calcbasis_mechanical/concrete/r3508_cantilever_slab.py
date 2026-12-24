"""mechanical/R-3508 — Cantilever slab, balcony or canopy: moment, steel and overturning (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..loads._gb_live_sources import gb55001
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    limit_depth,
    one_side_steel,
    statics,
    stress_block,
)

CALC_ID = "mechanical/R-3508"


def _formula(v, ctx):
    grade, steel, span = v["concrete"], v["steel"], v["overhang"]
    root = v["root_thickness"]
    tip = v["tip_thickness"] if v["tip_thickness"] is not None else root
    if tip > root:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tip_thickness must not be above root_thickness.",
            hint="The slab is thickest at its root.",
        )
    h0 = root - v["bar_edge"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_edge must be below root_thickness.",
            hint="It is the cover and half a bar.",
        )
    lean = v["turning_depth"] / 1e3
    gamma, dead_factor, live_factor = v["unit_weight"], v["dead_factor"], v["live_factor"]

    def about(arm):
        """Design moment about a line that lies arm behind the root, dead part and live part."""
        flat, wedge = gamma * tip / 1e3 * span, gamma * (root - tip) / 1e3 * span / 2.0
        dead = flat * (span / 2.0 + arm) + wedge * (span / 3.0 + arm)
        dead += v["finish_load"] * span * (span / 2.0 + arm) + v["edge_load"] * (span + arm)
        live = max(v["live_load"] * span * (span / 2.0 + arm), v["point_load"] * (span + arm))
        return dead_factor * dead, live_factor * live

    dead, live = about(0.0)
    moment = dead + live
    if moment <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the slab has no load.", hint="Enter the loads.")
    weight = gamma * (tip + root) / 2e3 * span + v["finish_load"] * span + v["edge_load"]
    shear = dead_factor * weight + live_factor * max(v["live_load"] * span, v["point_load"])
    fc, ft = CONCRETE[grade][0], CONCRETE[grade][1]
    fy = STEEL[steel][1]
    found = one_side_steel(moment * 1e6, 1000.0, h0, stress_block(grade)[0] * fc, fy)
    if found is None or found[1] > limit_depth(grade, steel) * h0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the slab is too thin for this moment.", hint="Make it thicker at the root."
        )
    least = max(0.0020, 0.45 * ft / fy) * 1000.0 * root
    needed = max(found[0], least)
    strength = 0.7 * ft * h0 * min((800.0 / max(h0, 800.0)) ** 0.25, 1.0)
    if shear > strength * (1.0 + 1e-9):
        ctx.warn(
            "shear",
            "The shear force at the root is above the strength of a slab without stirrups. Make the slab thicker.",
        )
    result = {
        "moment": moment,
        "steel_needed": needed,
        "steel_by_moment": found[0],
        "least_steel": least,
        "shear": shear,
        "shear_utilization": 100.0 * shear / strength,
        "live_moment": live,
        "slenderness": span * 1e3 / root,
    }
    group = {k: v[k] for k in ("holding_load", "holding_arm", "holding_factor")}
    given = [k for k, x in group.items() if x is not None]
    if given:
        missing = [k for k, x in group.items() if x is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the overturning check also needs {', '.join(missing)}.",
                hint="Give the load that holds the slab, its distance from the face and the share that may count.",
            )
        arm = v["holding_arm"] - lean
        if arm <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: holding_arm must be above turning_depth.",
                hint="The load must lie behind the line about which the slab turns.",
            )
        over = sum(about(lean))
        hold = v["holding_factor"] * v["holding_load"] * arm
        result.update(
            {
                "overturning_moment": over,
                "holding_moment": hold,
                "overturning_utilization": 100.0 * over / hold,
                "needed_holding_load": over / (v["holding_factor"] * arm),
            }
        )
        if over > hold * (1.0 + 1e-9):
            ctx.warn(
                "overturning",
                "The load that holds the slab is too small: the slab tips over. Tie it into the floor or load it more.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cantilever slab, balcony or canopy: moment, steel and overturning (GB/T 50010)",
        version="1.0.0",
        summary="Design moment and top steel at the root of a cantilever slab with an even load, a load at its edge and a man load, shear at the root, and safety against overturning, to GB/T 50010 and statics.",
        keywords=(
            "cantilever slab",
            "balcony",
            "canopy",
            "overturning",
            "top reinforcement",
            "GB/T 50010",
            "悬挑板",
            "阳台",
            "雨篷",
            "抗倾覆",
            "悬臂板配筋",
        ),
        inputs=(
            positive("overhang", "Length of the slab from the face of its support.", "m", "l"),
            positive("root_thickness", "Thickness at the root.", "mm", "h_r"),
            positive("tip_thickness", "Thickness at the free edge. Left out: as at the root.", "mm", "h_t", False),
            CONCRETE_GRADE,
            BARS,
            not_negative("live_load", "Live load.", "kPa", "q_k"),
            zero("finish_load", "Finish and plaster.", "kPa", "g_f", "no finish"),
            zero("edge_load", "Parapet or railing along the free edge.", "kN/m", "G_e", "no parapet"),
            zero(
                "point_load",
                "Load of a man or of building work at the free edge per metre. The larger one of it and the live load counts.",
                "kN/m",
                "F",
                "no such load",
            ),
            Param(
                "bar_edge",
                "From the top face to the centre of the main bars.",
                unit="mm",
                symbol="a_s",
                default=25.0,
                default_reason="20 mm cover and a thin bar",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_weight",
                "Unit weight of the slab.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Partial factor of the live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            zero(
                "turning_depth",
                "Distance from the face to the line about which the slab turns, inside the support.",
                "mm",
                "x_0",
                "the slab turns about the face",
            ),
            positive(
                "holding_load",
                "Characteristic dead load that holds the slab down, per metre: wall and floor on its back part.",
                "kN/m",
                "G_r",
                False,
            ),
            positive("holding_arm", "Distance of this load from the face.", "m", "l_r", False),
            Param(
                "holding_factor",
                "Share of the holding load that may count. Take it from the code for your wall. It must not be above 1.",
                unit="1",
                symbol="k_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment", "Design moment at the root per metre.", "kN*m/m", "m"),
            Output("steel_needed", "Top bars that are needed.", "mm**2/m", "a_n"),
            Output("steel_by_moment", "Top bars from the moment alone.", "mm**2/m", "a_m"),
            Output("least_steel", "Least top bars.", "mm**2/m", "a_min"),
            Output("shear", "Design shear force at the root.", "kN/m", "v"),
            Output("shear_utilization", "Shear force over the strength.", "percent", "η_v"),
            Output("live_moment", "Part of the live load or man load in the moment.", "kN*m/m", "m_q"),
            Output("slenderness", "Length over root thickness.", "1", "λ"),
            Output("overturning_moment", "Design moment that tips the slab over.", "kN*m/m", "m_o"),
            Output("holding_moment", "Moment that holds it.", "kN*m/m", "m_h"),
            Output("overturning_utilization", "Tipping moment over holding moment.", "percent", "η_o"),
            Output("needed_holding_load", "Holding load that is needed.", "kN/m", "G_n"),
        ),
        formulas=(
            "m = γ_G·[γ·h_t·l²/2 + γ·(h_r − h_t)·l²/6 + g_f·l²/2 + G_e·l] + m_q",
            "m_q = γ_Q·max(q_k·l²/2, F·l)",
            "a_m = α_1·f_c·x/f_y with m = α_1·f_c·x·(h_0 − x/2), h_0 = h_r − a_s, x ≤ ξ_b·h_0",
            "a_min = max(0.20 %, 45·f_t/f_y %)·h_r, a_n = max(a_m, a_min)",
            "v = γ_G·[γ·(h_r + h_t)·l/2 + g_f·l + G_e] + γ_Q·max(q_k·l, F)",
            "η_v = v/(0.7·β_h·f_t·h_0), β_h = (800/h_0)^(1/4) for h_0 above 800 mm, else 1",
            "m_o = the same loads with all arms longer by x_0",
            "m_h = k_r·G_r·(l_r − x_0), η_o = m_o/m_h, G_n = m_o/[k_r·(l_r − x_0)]",
            "λ = l/h_r",
        ),
        assumptions=("The slab is held along its whole root and bends one way.",),
        limitations=(
            SCOPE,
            "The least thickness of cantilever slabs is in mechanical/R-3001.",
            "Corners of balconies need extra bars.",
            "GB 50009 also gives point loads for canopies. Spread them over the width before you enter them.",
            "Upward wind on a canopy is not covered.",
            "Until the concrete is hard and the holding load stands, the slab needs props.",
        ),
        sources=(
            gb50010("6.2.10, 6.3.3, 8.5.1", "Bending, shear and least steel."),
            gb50010("9.1.2", "Cantilever slabs."),
            gb55001("3.1.13", "Partial factors 1.3 and 1.5."),
            statics,
        ),
        related=(
            "mechanical/R-3001",
            "mechanical/R-3002",
            "mechanical/R-3501",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
