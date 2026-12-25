"""mechanical/C-4303 — Bending steel of a pad footing and anchorage of its bars (Eurocode 2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._codes import SCOPE_EN as SCOPE
from ._codes import YIELD_STRENGTH, bending_steel, check_range, en1992, slab_minimum_steel
from ._gb import positive
from ._pad import CENTRED, WEIGHT, pad_inputs, read_pad
from .c1412_anchorage_by_code import _en1992 as anchorage

CALC_ID = "mechanical/C-4303"


def _formula(v, ctx):
    f, fy, bar = v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range("en1992", f, fy, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d, h = pad.d, v["height"]
    along_l, along_b = pad.moment_l(), pad.moment_b()
    first_l = bending_steel("en1992", f, fy, along_l, pad.width, d, CALC_ID)
    first_b = bending_steel("en1992", f, fy, along_b, pad.length, d, CALC_ID)
    least_l = slab_minimum_steel("en1992", f, fy, pad.width, d, h)
    least_b = slab_minimum_steel("en1992", f, fy, pad.length, d, h)
    steel_l, steel_b = max(first_l, least_l), max(first_b, least_b)
    x = h / 2.0
    room = x - v["side_cover"]
    if room <= 0.0 or x >= min(pad.out_l, pad.out_b):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the footing is too thick for its overhang for this model of the bar ends (h/2 = {x:.4g} mm).",
            hint="h/2 must be above side_cover and below the overhang. Bend the bars up, or check a plain footing with mechanical/C-4004.",
        )
    worst = None
    for name, out, column, wide, steel, pressure in (
        ("l", pad.out_l, pad.c1, pad.width, steel_l, pad.mean + pad.edge * (1.0 - x / pad.length)),
        ("b", pad.out_b, pad.c2, pad.length, steel_b, pad.mean),
    ):
        reaction = pressure * wide * x
        arm = out + 0.15 * column - x / 2.0
        force = reaction * arm / (0.9 * d)
        share = force / (steel * fy / 1.15)
        data = {"position": "bottom", "cover": None, "spacing": None, "lap_share": 100.0}
        needed = anchorage(data, bar, f, fy, share)["anchorage_length"] if share <= 1.0 else math.inf
        if worst is None or needed / room > worst["needed"] / room:
            worst = {
                "needed": needed,
                "force": force,
                "reaction": reaction,
                "arm": arm,
                "stress": force / steel,
                "name": name,
            }
    if math.isinf(worst["needed"]):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: near the edge the bars would need more than their design strength.",
            hint="Use more steel or a thicker footing.",
        )
    use = 100.0 * worst["needed"] / room
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "bend_bars_up", "Straight bars are not anchored at the edge. Bend them up, use thinner bars or more steel."
        )
    if bar < 8.0:
        ctx.warn("thin_bars", "Bars in footings should be at least 8 mm thick (9.8.2.1).")
    if first_l < least_l and first_b < least_b:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides in both directions, not the moment.")
    return {
        "steel_l": steel_l,
        "steel_b": steel_b,
        "anchorage_utilization": use,
        "moment_l": along_l / 1e6,
        "moment_b": along_b / 1e6,
        "steel_by_moment_l": first_l,
        "steel_by_moment_b": first_b,
        "minimum_steel_l": least_l,
        "minimum_steel_b": least_b,
        "available_length": room,
        "needed_length": worst["needed"],
        "edge_force": worst["force"] / 1e3,
        "edge_reaction": worst["reaction"] / 1e3,
        "outer_arm": worst["arm"],
        "edge_stress": worst["stress"],
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending steel of a pad footing and anchorage of its bars (Eurocode 2)",
        version="1.0.0",
        summary="Moments at the column face, steel in both directions and the check that straight bars are anchored at the edge of the footing, to EN 1992-1-1, 9.8.2.",
        keywords=(
            "pad footing reinforcement",
            "anchorage of footing bars",
            "EN 1992-1-1",
            "Eurocode 2",
            "tensile force at edge",
            "欧标基础配筋",
            "独立基础受弯",
            "钢筋端部锚固",
            "欧标锚固",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            positive(
                "bar_diameter",
                "Diameter of the bars.",
                "mm",
                "φ",
                hard_max=40.0,
                range_reason="thicker bars need extra rules",
            ),
            positive("side_cover", "Concrete cover at the end of the bars.", "mm", "c_e"),
        ),
        outputs=(
            Output("steel_l", "Steel along the length, on the whole width.", "mm**2", "A_s1"),
            Output("steel_b", "Steel along the width, on the whole length.", "mm**2", "A_s2"),
            Output(
                "anchorage_utilization",
                "Needed over available anchorage length of a straight bar, in the worse direction.",
                "percent",
                "η",
            ),
            Output("moment_l", "Moment at the column face, along the length.", "kN*m", "M_1"),
            Output("moment_b", "Moment at the column face, along the width.", "kN*m", "M_2"),
            Output("steel_by_moment_l", "Steel for the moment along the length.", "mm**2", "A_m1"),
            Output("steel_by_moment_b", "Steel for the moment along the width.", "mm**2", "A_m2"),
            Output("minimum_steel_l", "Smallest steel along the length.", "mm**2", "A_min1"),
            Output("minimum_steel_b", "Smallest steel along the width.", "mm**2", "A_min2"),
            Output("available_length", "Length for the anchorage at x = h/2.", "mm", "l_b"),
            Output("needed_length", "Anchorage length that the bars need there.", "mm", "l_bd"),
            Output("edge_force", "Tension in all bars at x.", "kN", "F_s"),
            Output("edge_reaction", "Soil force between the edge and x.", "kN", "R"),
            Output("outer_arm", "Lever arm of this force to the column.", "mm", "z_e"),
            Output("edge_stress", "Stress in the bars at x.", "MPa", "σ_s"),
            Output("effective_depth", "Mean effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), q_m = 6·M/(B·L²), l_1 = (L − c_1)/2, l_2 = (B − c_2)/2",
            "M_1 = B·l_1²·(q/2 + q_m/L·(c_1/2 + 2·l_1/3)), M_2 = L·q·l_2²/2",
            "A_m from M with the stress block of 3.1.7, f_cd = f_ck/1.5, f_yd = f_yk/1.15",
            "A_min = max(0.26·f_ctm/f_yk, 0.0013)·b·d, A_s = max(A_m, A_min)",
            "x = h/2, l_b = x − c_e, R = soil force on the length x",
            "z_e = l + 0.15·c − x/2, F_s = R·z_e/(0.9·d), σ_s = F_s/A_s",
            "l_bd = φ/4·σ_s/f_bd ≥ 10·φ and 100 mm, η = l_bd/l_b",
        ),
        assumptions=(
            CENTRED,
            WEIGHT,
            "The effective depth is the mean of the two layers of bars.",
            "z_e with e = 0.15·c and an inner lever arm of 0.9·d, the simple values of 9.8.2.2(3).",
        ),
        limitations=(
            SCOPE,
            "The anchorage check takes exactly the steel A_s. More steel lowers the stress and the length.",
            "Bars that are bent up may need the check at a larger x too (9.8.2.2(5)).",
            "Rules for the smallest steel of footings differ between National Annexes.",
        ),
        sources=(
            en1992(
                "3.1.7, 5.4, 8.4, 9.2.1.1 and 9.8.2, expression (9.13)",
                "Bending, smallest steel and anchorage in footings.",
            ),
        ),
        related=(
            "mechanical/C-4301",
            "mechanical/C-1405",
            "mechanical/C-1412",
            "mechanical/C-4203",
        ),
        formula=_formula,
    )
)
