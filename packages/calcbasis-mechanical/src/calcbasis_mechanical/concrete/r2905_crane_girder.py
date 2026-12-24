"""mechanical/R-2905 — Concrete crane girder: bending, shear and torsion (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_live_sources import gb55001
from ._beam import (
    SCOPE,
    gb50010,
    statics,
)

CALC_ID = "mechanical/R-2905"


def _formula(v, ctx):
    span, base = v["span"] * 1000.0, v["wheel_base"] * 1000.0
    if (v["crane_gap"] is None) != (v["cranes"] == "one"):
        raise CalcError(
            "missing_input" if v["crane_gap"] is None else "invalid_value",
            f"{CALC_ID}: crane_gap belongs to two cranes.",
            hint="It is the distance between the nearest wheels of the two cranes.",
        )
    places = [0.0, base]
    if v["cranes"] == "two":
        gap = v["crane_gap"] * 1000.0
        places += [base + gap, 2.0 * base + gap]
    load = v["wheel_load"] * 1000.0 * v["impact_factor"] * v["crane_factor"] * v["live_factor"]
    side = v["side_load"] * 1000.0 * v["crane_factor"] * v["live_factor"]
    own = v["dead_load"] * v["dead_factor"]
    turn = load * v["rail_offset"] + side * v["rail_height"]
    best = (own * span**2 / 8.0, 0.0, span / 2.0)
    for first in range(len(places)):
        for last in range(first, len(places)):
            group = places[first : last + 1]
            count = len(group)
            middle = sum(group) / count
            for wheel in group:
                offset = middle - wheel
                x = span / 2.0 - count * load * offset / (2.0 * count * load + own * span)
                if x + group[0] - wheel < 0.0 or x + group[-1] - wheel > span:
                    continue
                before = sum(wheel - other for other in group if other < wheel)
                bend = count * load * (span - x - offset) * x / span - load * before
                total = bend + own * x * (span - x) / 2.0
                if total > best[0]:
                    best = (total, bend, x)
    share = 0.0
    for first in range(len(places)):
        share = max(
            share,
            sum((span - (place - places[first])) / span for place in places[first:] if place - places[first] < span),
        )
    return {
        "wheel_design_load": load / 1000.0,
        "moment": best[0] / 1e6,
        "crane_moment": best[1] / 1e6,
        "moment_place": best[2] / 1000.0,
        "wheel_sum": share,
        "shear": (load * share + own * span / 2.0) / 1000.0,
        "side_moment": best[1] * side / load / 1e6,
        "side_shear": side * share / 1000.0,
        "torsion": turn * share / 1e6,
        "ground_load": load * share / v["live_factor"] / v["impact_factor"] / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Concrete crane girder: bending, shear and torsion (GB/T 50010)",
        version="1.0.0",
        summary="Largest bending moment, shear, sideways moment and torsion in a simply supported concrete crane girder while the wheels of one or two cranes move along it.",
        keywords=(
            "crane girder",
            "crane beam",
            "runway beam",
            "moving load",
            "wheel load",
            "influence line",
            "torsion",
            "GB/T 50010",
            "吊车梁",
            "混凝土吊车梁",
            "轮压",
            "最大弯矩",
            "移动荷载",
            "扭矩",
        ),
        inputs=(
            positive("span", "Span of the girder between its bearings.", "m", "l"),
            Param(
                "cranes",
                "Cranes on the same runway that can meet on this girder.",
                kind="choice",
                choices=("one", "two"),
            ),
            positive("wheel_load", "Largest characteristic load of one wheel.", "kN", "P_k"),
            positive("wheel_base", "Distance between the two wheels of one crane on this rail.", "m", "W"),
            positive("crane_gap", "Distance between the nearest wheels of two cranes that touch.", "m", "c", False),
            not_negative(
                "side_load",
                "Characteristic sideways load at one wheel, from braking of the trolley or from skewing.",
                "kN",
                "H_k",
            ),
            positive("dead_load", "Characteristic weight of the girder, rail and topping.", "kN/m", "g_k"),
            Param(
                "rail_height",
                "Height of the top of the rail above the shear centre of the girder.",
                unit="mm",
                symbol="h_r",
                default=0.0,
                default_reason="no torsion from the side load",
                hard_min=0.0,
            ),
            Param(
                "rail_offset",
                "Distance of the wheel load from the middle of the web.",
                unit="mm",
                symbol="e",
                default=20.0,
                default_reason="a usual allowance for the place of the rail",
                hard_min=0.0,
            ),
            Param(
                "impact_factor",
                "Factor for the shocks of the crane on the vertical load.",
                unit="1",
                symbol="μ",
                default=1.05,
                default_reason="working grades A1 to A5; give 1.1 for A6 to A8 and hard hooks",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "crane_factor",
                "Reduction for several cranes at the same time.",
                unit="1",
                symbol="ψ",
                default=1.0,
                default_reason="no reduction; the load code allows one for two cranes",
                hard_min=0.7,
                hard_max=1.0,
            ),
            Param(
                "live_factor",
                "Partial factor of the crane load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13; give 1.0 for deflection and fatigue",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13; give 1.0 for deflection and fatigue",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("wheel_design_load", "Design load of one wheel.", "kN", "P"),
            Output("moment", "Largest bending moment with the dead load.", "kN*m", "M"),
            Output("crane_moment", "Part of it from the crane.", "kN*m", "M_c"),
            Output("moment_place", "Its place from one bearing.", "m", "x_m"),
            Output("wheel_sum", "Sum of the influence of the wheels at a bearing.", "1", "Σy"),
            Output("shear", "Largest shear at a bearing.", "kN", "V"),
            Output("side_moment", "Sideways bending moment at the same place.", "kN*m", "M_y"),
            Output("side_shear", "Sideways force at a bearing.", "kN", "V_y"),
            Output("torsion", "Largest torsion at a bearing.", "kN*m", "T"),
            Output("ground_load", "Characteristic crane load on the column from this one span.", "kN", "R_k"),
        ),
        formulas=(
            "P = γ_Q·ψ·μ·P_k, H = γ_Q·ψ·H_k, g = γ_G·g_k",
            "x_m = l/2 − n·P·e_n/(2·n·P + g·l), e_n: from the wheel to the middle of its group of n wheels",
            "M_c = n·P·(l − x_m − e_n)·x_m/l − P·Σa_i, a_i: distance of the wheels before it",
            "M = M_c + g·x_m·(l − x_m)/2, the largest over all groups and wheels",
            "Σy = Σ(1 − s_i/l), s_i: distance of the wheel from the bearing",
            "V = P·Σy + g·l/2, V_y = H·Σy",
            "M_y = M_c·H/P",
            "T = (P·e + H·h_r)·Σy",
            "R_k = ψ·P_k·Σy",
        ),
        assumptions=(
            "The girder is simply supported and both ends are held against twist.",
            "All wheels carry the same load, and each crane has two wheels on this rail.",
            "The largest moment lies under a wheel. The page puts each wheel in the place where its moment is largest, and takes the worst.",
        ),
        limitations=(
            SCOPE,
            "For strength use the design loads. For fatigue GB/T 50010 counts one crane with characteristic loads.",
            "Check bending, shear and torsion together with the pages for sections. When T is not above 0.175·f_t·W_t, torsion may be left out of the strength check, 6.4.12.",
            "Cranes with four or more wheels on a rail, and continuous girders, are not covered.",
        ),
        sources=(
            gb50010("6.4.12 and 6.7.2", "When torsion counts, and loads for fatigue."),
            gb55001("3.1.13", "Partial factors of the loads."),
            statics,
        ),
        related=(
            "mechanical/R-2906",
            "mechanical/R-7207",
            "mechanical/R-2201",
            "mechanical/R-4801",
        ),
        formula=_formula,
    )
)
