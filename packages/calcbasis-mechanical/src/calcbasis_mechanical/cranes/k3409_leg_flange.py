"""mechanical/K-3409 — bolted flange between girder and leg of a gantry crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3409"


def _formula(v, ctx):
    rows, columns = int(v["rows"]), int(v["columns"])
    deep, wide = v["row_distance"], v["column_distance"]
    long, broad = v["flange_length"], v["flange_width"]
    if deep >= long or wide >= broad:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolts lie outside the flange.",
            hint="row_distance must be smaller than flange_length, and column_distance smaller than flange_width.",
        )
    ys = [(-0.5 + j / (rows - 1)) * deep for j in range(rows)]
    xs = [(-0.5 + j / (columns - 1)) * wide for j in range(columns)]
    if v["pattern"] == "edge":
        spots = [(x, y) for x in xs for y in ys if abs(x) > wide * 0.4999 or abs(y) > deep * 0.4999]
    else:
        spots = [(x, y) for x in xs for y in ys]
    count = len(spots)
    ix, iy = sum(y**2 for _, y in spots), sum(x**2 for x, _ in spots)
    push, mx, my = v["axial_force"], v["moment_x"], v["moment_y"]
    bend = mx * 1e6 * (deep / 2.0) / ix + my * 1e6 * (wide / 2.0) / iy
    pull = max(bend / 1000.0 - push / count, 0.0)
    area = long * broad - v["opening_length"] * v["opening_width"]
    if v["opening_length"] >= long or v["opening_width"] >= broad:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the opening is larger than the flange.",
            hint="Enter the hole in the middle of the flange, or leave it out.",
        )
    sx = (broad * long**3 - v["opening_width"] * v["opening_length"] ** 3) / (6.0 * long)
    sy = (long * broad**3 - v["opening_length"] * v["opening_width"] ** 3) / (6.0 * broad)
    clamp = count * v["preload"]
    even = (clamp + push) * 1000.0 / area
    tilt = mx * 1e6 / sx + my * 1e6 / sy
    slide = math.hypot(v["shear_x"], v["shear_y"])
    turn = v["torque"] * 1e6 / math.sqrt((ix + iy) / count) / count / 1000.0
    out = {
        "bolt_count": float(count),
        "bolt_pull": pull,
        "pull_ratio": 100.0 * pull / v["preload"],
        "smallest_pressure": even - tilt,
        "largest_pressure": even + tilt,
        "slip_force": slide + turn * count,
    }
    grip = v["friction"] * (clamp + push)
    if out["slip_force"] > 0.0:
        out["slip_safety"] = max(grip, 0.0) / out["slip_force"]
        if out["slip_safety"] < 1.0:
            ctx.warn("slips", "Friction does not hold the joint. It slips until the bolt shanks bear on the holes.")
    if tilt > 0.0:
        out["opening_factor"] = max(even / tilt, 0.0)
    if even - tilt < 0.0:
        ctx.warn("gap", "The flange opens at one corner. The bolts there get more force than this page shows.")
    if pull > v["preload"]:
        ctx.warn("preload_lost", "The outer bolt gets a larger pull than its preload.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted flange between crane girder and leg",
        version="1.0.0",
        summary="Pull in the corner bolt, pressure between the flanges and safety against slip of a rectangular bolted flange between the girder and the leg of a gantry crane, with bending about both axes.",
        keywords=(
            "gantry crane leg flange bolts",
            "bolted flange girder leg connection",
            "rectangular flange biaxial bending preload",
            "支腿 主梁 法兰 螺栓",
            "门式起重机 支腿 法兰 连接",
            "端梁 法兰 高强螺栓 接头",
        ),
        inputs=(
            Param(
                "axial_force",
                "Force across the joint, compression positive.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="none given",
            ),
            optional_zero("moment_x", "Moment that bends the joint along its length.", "kN*m", "M_x", "none given"),
            optional_zero("moment_y", "Moment that bends the joint along its width.", "kN*m", "M_y", "none given"),
            optional_zero("shear_x", "Shear force along the width.", "kN", "Q_x", "none given"),
            optional_zero("shear_y", "Shear force along the length.", "kN", "Q_y", "none given"),
            optional_zero("torque", "Moment that twists the joint in its plane.", "kN*m", "T", "none given"),
            positive("flange_length", "Length of the contact face.", "mm", "L"),
            positive("flange_width", "Width of the contact face.", "mm", "b"),
            optional_zero("opening_length", "Length of the hole in the middle.", "mm", "L_0", "no hole"),
            optional_zero("opening_width", "Width of the hole in the middle.", "mm", "b_0", "no hole"),
            Param("rows", "Bolts along the length.", symbol="n_y", whole=True, hard_min=2.0, hard_max=60.0),
            Param("columns", "Bolts along the width.", symbol="n_x", whole=True, hard_min=2.0, hard_max=60.0),
            positive("row_distance", "First to last bolt along the length.", "mm", "d_y"),
            positive("column_distance", "First to last bolt along the width.", "mm", "d_x"),
            Param(
                "pattern",
                "Where the bolts sit: edge (one ring along the edge) or full (every row and column).",
                kind="choice",
                choices=("edge", "full"),
                default="edge",
                default_reason="usual for a box section",
            ),
            positive("preload", "Preload of one bolt.", "kN", "F_p"),
            positive("friction", "Friction between the flanges.", None, "μ", hard_max=1.0),
        ),
        outputs=(
            Output("bolt_pull", "Largest outside pull on a bolt, at the corner.", "kN", "F_t"),
            Output("pull_ratio", "This pull over the preload.", "percent", "κ"),
            Output("smallest_pressure", "Smallest pressure between the flanges. Negative: a gap.", "MPa", "p_min"),
            Output("largest_pressure", "Largest pressure between the flanges.", "MPa", "p_max"),
            Output("opening_factor", "Moments may grow by this factor until the flange opens.", "1", "ν_g"),
            Output("slip_force", "Force that wants to slide the joint.", "kN", "Q"),
            Output("slip_safety", "Safety against slip.", "1", "ν_s"),
            Output("bolt_count", "Number of bolts.", "1", "n"),
        ),
        formulas=(
            "n = 2·(n_x + n_y) − 4 (edge); n = n_x·n_y (full)",
            "F_t = max(M_x·(d_y/2)/Σy² + M_y·(d_x/2)/Σx² − N/n, 0), κ = F_t/F_p",
            "A = L·b − L_0·b_0, W_x = (b·L³ − b_0·L_0³)/(6·L), W_y = (L·b³ − L_0·b_0³)/(6·b)",
            "p_0 = (n·F_p + N)/A, p_M = M_x/W_x + M_y/W_y",
            "p_min = p_0 − p_M, p_max = p_0 + p_M, ν_g = p_0/p_M",
            "r = √[(Σx² + Σy²)/n], Q = √(Q_x² + Q_y²) + T/r",
            "ν_s = μ·(n·F_p + N)/Q",
        ),
        assumptions=(
            "The flanges are stiff and stay flat, and the preload keeps them closed.",
            "The bolts sit evenly between the first and the last one, and the group is centred on the flange.",
            "Shear and twist go through friction, which is spread evenly over the bolts.",
        ),
        limitations=(
            "Thin flanges bend and pry on the bolts, which adds pull. Use stiffeners between the bolts or check the prying.",
            "The rule for the largest pull on a preloaded bolt comes from your bolt code. Many codes stay well below the preload.",
            "The bolt pull is the outside force. The force in the shank grows less as long as the flange stays closed.",
            "A hinged leg has a pin instead. Use the page for pins.",
            "Welds between flange and box, and fatigue, are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-2105", "mechanical/K-3402", "mechanical/K-3404", "mechanical/B-35"),
        formula=_formula,
    )
)
