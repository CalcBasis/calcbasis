"""mechanical/R-6602 — Cut length of stirrups and bent bars (GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    statics,
)
from ._prestress import (
    gb50666,
)

CALC_ID = "mechanical/R-6602"


def _formula(v, ctx):
    d, steel, shape = v["bar_diameter"], v["steel"], v["shape"]
    thick = d >= 28.0
    least = {"HPB300": 2.5, "HRB400": 4.0, "HRB500": 7.0 if thick else 6.0}[steel]
    if v["frame_corner"] == "yes":
        if shape == "stirrup":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: frame_corner is for bars along beams and columns, not for stirrups.",
                hint="Leave frame_corner out.",
            )
        least = 16.0 if thick else 12.0
    smallest = least * d
    if shape == "stirrup" and v["held_bar"] is not None:
        smallest = max(smallest, v["held_bar"])
    bend = v["bend_diameter"] if v["bend_diameter"] is not None else smallest
    if bend < smallest * (1.0 - 1e-9):
        ctx.warn("bend_too_tight", f"The bend needs an inner diameter of at least {smallest:.4g} mm (5.3.4).")
    middle, outer = (bend + d) / 2.0, bend / 2.0 + d
    right = 2.0 * outer - math.pi / 2.0 * middle
    result = {"bend_used": bend, "right_angle_deduction": right}
    sides = [v[name] for name in ("side_1", "side_2", "side_3")]

    def need(names):
        missing = [name for name in names if v[name] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this shape needs {', '.join(missing)}.",
                hint="See the text of these inputs.",
            )

    if shape == "stirrup":
        need(("side_2",))
        if min(sides[:2]) < 2.0 * outer:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: a side is too short for its two bends.", hint="Use a smaller bar."
            )
        quake = v["seismic"] == "yes"
        angle = 135.0 if quake or v["hook"] == "135" else 90.0
        tail = max(10.0 * d, 75.0) if quake else 5.0 * d
        hook = math.radians(angle) * middle + tail - outer
        length = 2.0 * (sides[0] + sides[1]) - 3.0 * right + 2.0 * hook
        result.update({"hook_addition": hook, "hook_tail": tail})
    else:
        if shape == "bends":
            used = [side for side in sides if side is not None]
            if len(used) < 2 or (sides[1] is None):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a bar with one bend needs side_1 and side_2, with two bends also side_3.",
                    hint="Sides are outside sizes.",
                )
            if min(used[0], used[-1]) < outer or (len(used) == 3 and used[1] < 2.0 * outer):
                raise CalcError(
                    "out_of_scope", f"{CALC_ID}: a side is too short for its bends.", hint="Use a smaller bar."
                )
            length = sum(used) - (len(used) - 1) * right
        else:
            need(("crank_height", "crank_angle"))
            angle = math.radians(v["crank_angle"])
            rise = v["crank_height"] - d
            loss = 2.0 * middle * math.tan(angle / 2.0) - angle * middle
            slope = rise / math.sin(angle)
            if rise <= 0.0 or slope < 2.0 * middle * math.tan(angle / 2.0):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the crank is too low for its two bends.",
                    hint="crank_height is the outside height of the bar.",
                )
            count = v["cranks"]
            if count * rise / math.tan(angle) >= v["side_1"]:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the slopes are longer than the bar.",
                    hint="side_1 is the whole length seen from the side.",
                )
            length = v["side_1"] + count * (slope - rise / math.tan(angle) - 2.0 * loss)
            result.update({"slope_length": slope, "crank_deduction": loss})
        if v["end_hooks"] == "yes":
            hook = math.pi * middle + 3.0 * d - outer
            length += 2.0 * hook
            result.update({"hook_addition": hook, "hook_tail": 3.0 * d})
    weight = 7850.0 * math.pi * d**2 / 4.0 * 1e-9 * length
    result.update({"cut_length": length, "weight": weight, "total_weight": weight * v["pieces"]})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cut length of stirrups and bent bars (GB 50666)",
        version="1.0.0",
        summary="Length to cut for a closed stirrup, a bar with right-angle bends or a cranked bar, from the outside sizes and the bend diameters of GB 50666, 5.3.4 to 5.3.6, with hooks and the weight.",
        keywords=(
            "cut length",
            "bar bending schedule",
            "stirrup",
            "hook",
            "bend diameter",
            "bend deduction",
            "cranked bar",
            "钢筋下料长度",
            "弯曲调整值",
            "箍筋",
            "弯起钢筋",
            "弯钩",
            "GB 50666",
        ),
        inputs=(
            Param(
                "shape",
                "stirrup: closed rectangle with two hooks at one corner. bends: bar with one or two right-angle bends. crank: straight bar that goes up or down on a slope.",
                kind="choice",
                choices=("stirrup", "bends", "crank"),
            ),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            BARS,
            positive(
                "side_1",
                "Outside size. stirrup: first side. bends: first leg. crank: whole length of the bar seen from the side.",
                "mm",
                "l_1",
            ),
            positive("side_2", "Outside size of the second side or leg.", "mm", "l_2", False),
            positive("side_3", "bends: outside size of the third leg, for two bends.", "mm", "l_3", False),
            positive("crank_height", "crank: outside height of the bar at the crank.", "mm", "h_c", False),
            Param(
                "crank_angle",
                "crank: angle of the slope.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="the usual slope",
                hard_min=15.0,
                hard_max=75.0,
            ),
            Param(
                "cranks",
                "crank: number of slopes.",
                whole=True,
                unit="1",
                symbol="n_c",
                default=1.0,
                default_reason="one slope",
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "seismic",
                "stirrup: whether the member is designed for earthquakes. The hooks are then 135° with a long tail.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a usual member",
            ),
            Param(
                "hook",
                "stirrup: angle of the hooks in degrees without earthquakes.",
                kind="choice",
                choices=("90", "135"),
                default="135",
                default_reason="holds better than 90°",
            ),
            positive("held_bar", "stirrup: diameter of the bar in the corner of the stirrup.", "mm", "d_l", False),
            Param(
                "end_hooks",
                "bends and crank: whether both ends have hooks of 180°, as plain bars need in tension.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ribbed bars",
            ),
            Param(
                "frame_corner",
                "bends: whether the bar turns down at the outer joint of the top floor of a frame.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="any other place",
            ),
            positive(
                "bend_diameter", "Inner diameter of the bends. Left out: the smallest of 5.3.4.", "mm", "D", False
            ),
            Param(
                "pieces",
                "Number of such bars.",
                whole=True,
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="one bar",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("cut_length", "Length to cut, along the centre of the bar.", "mm", "L"),
            Output("weight", "Weight of one bar.", "kg", "m_1"),
            Output("total_weight", "Weight of all of these bars.", "kg", "m_n"),
            Output("bend_used", "Inner diameter of the bends.", "mm", "D_u"),
            Output("right_angle_deduction", "Length to take off for each right-angle bend.", "mm", "δ_90"),
            Output("hook_addition", "Length to add for one hook.", "mm", "l_h"),
            Output("hook_tail", "Straight part after the hook.", "mm", "l_t"),
            Output("slope_length", "Length of a slope between its bends, along the centre.", "mm", "l_s"),
            Output("crank_deduction", "Length to take off for each bend of a crank.", "mm", "δ_c"),
        ),
        formulas=(
            "r_m = (D_u + d)/2, r_o = D_u/2 + d",
            "δ_90 = 2·r_o − π/2·r_m",
            "Stirrup: L = 2·(l_1 + l_2) − 3·δ_90 + 2·l_h, l_h = θ_h·r_m + l_t − r_o",
            "Hooks of stirrups: l_t = 5·d; with earthquakes θ_h = 135° and l_t = max(10·d, 75 mm)",
            "Bends: L = Σl_i − n_b·δ_90 for n_b bends",
            "Crank: L = l_1 + n_c·[l_s − (h_c − d)/tan(θ) − 2·δ_c], l_s = (h_c − d)/sin(θ)",
            "δ_c = 2·r_m·tan(θ/2) − θ·r_m",
            "Hook of 180° at both ends: L grows by 2·l_h, l_h = π·r_m + 3·d − r_o",
            "Smallest D_u: 2.5·d for HPB300, 4·d for HRB400, 6·d for HRB500 (7·d from 28 mm), at frame corners 12·d (16·d from 28 mm); stirrups at least d_l",
            "m_1 = 7850 kg/m³·π·d²/4·L",
        ),
        assumptions=(
            "The centre line of the bar keeps its length when it is bent.",
            "All sizes are from outside to outside of the bar.",
        ),
        limitations=(
            "Follows GB 50666-2011. No newer edition was found in December 2026; check before use.",
            "Real machines and bars stretch a little. Bend one bar as a test before you cut a large number.",
            "Laps, couplers and the anchorage length are not added. They belong to the sizes you enter.",
            "Lapped or bundled bars in the corner of a stirrup need a larger bend that fits them.",
        ),
        sources=(
            gb50666("5.3.4 to 5.3.6", "Bend diameters and hooks."),
            statics,
        ),
        related=(
            "mechanical/R-6404",
            "mechanical/R-6407",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
